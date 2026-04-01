import json
import logging
import re
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional

import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

COMPANY = "Atlassian"
MIN_JOBS = 20
DETAIL_PAGE_DELAY_SECONDS = 0.6

LISTING_URL = "https://www.atlassian.com/company/careers/all-jobs"

SKILL_KEYWORDS = [
    "python", "java", "javascript", "typescript", "sql", "nosql", "aws", "azure", "gcp",
    "docker", "kubernetes", "react", "angular", "node", "spark", "hadoop", "airflow",
    "tensorflow", "pytorch", "machine learning", "nlp", "llm", "genai", "linux", "git",
    "rest", "graphql", "microservices", "ci/cd", "devops", "jira", "confluence",
]


def get_logger() -> logging.Logger:
    logger = logging.getLogger("atlassian_scraper")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    file_handler = logging.FileHandler("run_log.txt", mode="a", encoding="utf-8")
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    return logger


def iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def clean_text(value: Optional[str]) -> str:
    if not value:
        return ""
    value = re.sub(r"<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def extract_skills(description: str) -> Dict[str, List[str]]:
    text = description.lower()
    found = []
    for kw in SKILL_KEYWORDS:
        if re.search(rf"\b{re.escape(kw)}\b", text):
            found.append(kw)

    required = []
    preferred = []

    for sentence in re.split(r"[\n\r\.]+", description):
        s = sentence.lower()
        sentence_found = [kw for kw in found if re.search(rf"\b{re.escape(kw)}\b", s)]
        if not sentence_found:
            continue
        if any(word in s for word in ["required", "must have", "minimum", "mandatory"]):
            required.extend(sentence_found)
        if any(word in s for word in ["preferred", "nice to have", "plus", "desired"]):
            preferred.extend(sentence_found)

    required = sorted(set(required))
    preferred = sorted(set(preferred))
    if not required and found:
        required = sorted(set(found[: max(1, len(found) // 2)]))
    if not preferred and found:
        preferred = sorted(set([kw for kw in found if kw not in required]))

    return {
        "required_skills": required,
        "preferred_skills": preferred,
    }


def detect_work_mode(text: str) -> str:
    t = text.lower()
    if "hybrid" in t:
        return "Hybrid"
    if "remote" in t or "team anywhere" in t or "work from home" in t:
        return "Remote"
    if "onsite" in t or "on-site" in t or "in office" in t:
        return "On-site"
    return "Unknown"


def detect_seniority(text: str) -> str:
    t = text.lower()
    seniority_map = [
        ("intern", "Intern"),
        ("entry", "Entry"),
        ("associate", "Associate"),
        ("analyst", "Analyst"),
        ("senior", "Senior"),
        ("lead", "Lead"),
        ("principal", "Principal"),
        ("manager", "Manager"),
        ("director", "Director"),
    ]
    for key, value in seniority_map:
        if key in t:
            return value
    return "Unknown"


def collect_listing_urls(min_jobs: int, logger: logging.Logger) -> List[str]:
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-blink-features=AutomationControlled")

    driver = webdriver.Chrome(options=options)
    driver.get(LISTING_URL)
    time.sleep(10)

    urls = []
    seen = set()
    anchors = driver.find_elements("tag name", "a")
    for a in anchors:
        href = a.get_attribute("href")
        if not href:
            continue
        if "/company/careers/details/" not in href:
            continue
        clean = href.split("?")[0]
        if clean in seen:
            continue
        seen.add(clean)
        urls.append(clean)
        if len(urls) >= min_jobs:
            break

    driver.quit()
    logger.info("Collected %s Atlassian detail URLs", len(urls))
    return urls


def extract_detail_fields(html: str, detail_url: str) -> dict:
    title_match = re.search(r"<h1[^>]*>(.*?)</h1>", html, flags=re.IGNORECASE | re.DOTALL)
    title = clean_text(title_match.group(1) if title_match else "Unknown")

    team_match = re.search(r'"postingTeam":"([^"]*)"', html)
    location_match = re.search(r'"postingLocation":"([^"]*)"', html)
    commitment_match = re.search(r'"postingCommitment":"([^"]*)"', html)
    apply_match = re.search(r'"postingApplyUrl":"([^"]*)"', html)

    business_unit = clean_text(team_match.group(1) if team_match else "Unknown")
    location = clean_text(location_match.group(1) if location_match else "Unknown")
    commitment = clean_text(commitment_match.group(1) if commitment_match else "")
    apply_url = clean_text(apply_match.group(1) if apply_match else detail_url)

    # Pull descriptive text from the visible content area between title and apply button.
    description = ""
    if title_match:
        start = title_match.end()
        marker = html.find("Apply for this job", start)
        if marker != -1:
            description = clean_text(html[start:marker])
    if not description:
        description = clean_text(html)

    combined_text = " ".join([title, location, business_unit, commitment, description])
    skills = extract_skills(description or combined_text)

    return {
        "title": title or "Unknown",
        "company": COMPANY,
        "location": location or "Unknown",
        "work_mode": detect_work_mode(combined_text),
        "seniority": detect_seniority(combined_text),
        "business_unit": business_unit or "Unknown",
        "required_skills": skills["required_skills"],
        "preferred_skills": skills["preferred_skills"],
        "description": description,
        "apply_url": apply_url,
        "scraped_at": iso_now(),
    }


def scrape_jobs(min_jobs: int = MIN_JOBS) -> List[dict]:
    logger = get_logger()
    logger.info("Starting %s scraper", COMPANY)

    detail_urls = collect_listing_urls(min_jobs=min_jobs, logger=logger)
    if not detail_urls:
        raise RuntimeError("No Atlassian detail URLs collected.")

    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0"})

    jobs: List[dict] = []
    for idx, detail_url in enumerate(detail_urls, 1):
        try:
            logger.info("Fetching detail %s/%s: %s", idx, len(detail_urls), detail_url)
            html = session.get(detail_url, timeout=30).text
            parsed = extract_detail_fields(html, detail_url)
            jobs.append(parsed)
            if len(jobs) >= min_jobs:
                break
            time.sleep(DETAIL_PAGE_DELAY_SECONDS)
        except Exception as exc:
            logger.warning("Failed on %s: %s", detail_url, exc)

    logger.info("Finished %s scraper with %s jobs", COMPANY, len(jobs))
    return jobs[: max(min_jobs, len(jobs))]


def save_json(path: str, data: List[dict]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def upsert_combined_output(new_jobs: List[dict], company: str) -> None:
    try:
        with open("jobs_output.json", "r", encoding="utf-8") as f:
            existing = json.load(f)
            if not isinstance(existing, list):
                existing = []
    except FileNotFoundError:
        existing = []

    combined = existing + new_jobs
    deduped: List[dict] = []
    dedupe_keys = set()
    for item in combined:
        key = (
            item.get("company"),
            item.get("apply_url") or "",
            item.get("title") or "",
        )
        if key in dedupe_keys:
            continue
        dedupe_keys.add(key)
        deduped.append(item)

    save_json("jobs_output.json", deduped)


def main() -> None:
    jobs = scrape_jobs(MIN_JOBS)
    save_json("atlassian_jobs.json", jobs)
    upsert_combined_output(jobs, COMPANY)


if __name__ == "__main__":
    main()
