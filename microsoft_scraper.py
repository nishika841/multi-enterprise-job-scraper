import json
import logging
import re
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional

import requests

COMPANY = "Microsoft"
MIN_JOBS = 20
PAGE_SIZE = 10
REQUEST_DELAY_SECONDS = 1.0
MAX_PAGES = 5

SEARCH_PAGE = "https://apply.careers.microsoft.com/careers?query=software&start=0&pid=&sort_by=match"
SEARCH_API = "https://apply.careers.microsoft.com/api/pcsx/search"
DETAIL_API = "https://apply.careers.microsoft.com/api/pcsx/position_details"

SKILL_KEYWORDS = [
    "python", "java", "javascript", "typescript", "sql", "nosql", "aws", "azure", "gcp",
    "docker", "kubernetes", "react", "angular", "node", "spark", "hadoop", "airflow",
    "tensorflow", "pytorch", "machine learning", "nlp", "llm", "genai", "linux", "git",
    "rest", "graphql", "microservices", "ci/cd", "devops", "c#", ".net", "go", "rust",
]


def get_logger() -> logging.Logger:
    logger = logging.getLogger("microsoft_scraper")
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
    if "remote" in t or "work from home" in t:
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


def parse_listing(item: dict, detail: dict) -> dict:
    title = clean_text(item.get("name") or detail.get("name") or "Unknown")
    locations = item.get("locations") or detail.get("locations") or []
    location = clean_text(" | ".join(locations) if isinstance(locations, list) else str(locations)) or "Unknown"
    business_unit = clean_text(item.get("department") or detail.get("department") or "Unknown")

    raw_description = detail.get("jobDescription") or detail.get("description") or ""
    description = clean_text(raw_description)

    apply_url = f"https://apply.careers.microsoft.com/careers/job/{item.get('id')}"

    combined_text = " ".join([title, location, business_unit, description, clean_text(item.get("workLocationOption"))])
    skills = extract_skills(description or combined_text)

    return {
        "title": title,
        "company": COMPANY,
        "location": location,
        "work_mode": detect_work_mode((item.get("workLocationOption") or "") + " " + combined_text),
        "seniority": detect_seniority(combined_text),
        "business_unit": business_unit,
        "required_skills": skills["required_skills"],
        "preferred_skills": skills["preferred_skills"],
        "description": description,
        "apply_url": apply_url,
        "scraped_at": iso_now(),
    }


def scrape_jobs(min_jobs: int = MIN_JOBS) -> List[dict]:
    logger = get_logger()
    logger.info("Starting %s scraper", COMPANY)

    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0"})
    session.get(SEARCH_PAGE, timeout=30)

    jobs: List[dict] = []
    seen = set()

    for page in range(MAX_PAGES):
        start = page * PAGE_SIZE
        params = {"domain": "microsoft.com", "query": "", "start": start}
        logger.info("Fetching page %s start=%s", page + 1, start)
        response = session.get(
            SEARCH_API,
            params=params,
            headers={"Accept": "application/json", "X-Requested-With": "XMLHttpRequest", "Referer": SEARCH_PAGE},
            timeout=40,
        )
        if response.status_code != 200:
            logger.warning("Page fetch failed with status=%s", response.status_code)
            break

        data = response.json()
        positions = data.get("data", {}).get("positions", [])
        if not positions:
            logger.info("No more positions returned; stopping pagination")
            break

        for item in positions:
            position_id = item.get("id")
            if not position_id or position_id in seen:
                continue

            detail_resp = session.get(
                DETAIL_API,
                params={"domain": "microsoft.com", "position_id": position_id},
                headers={"Accept": "application/json", "X-Requested-With": "XMLHttpRequest", "Referer": SEARCH_PAGE},
                timeout=40,
            )
            detail = {}
            if detail_resp.status_code == 200:
                detail = detail_resp.json().get("data", {}) or {}

            parsed = parse_listing(item, detail)
            seen.add(position_id)
            jobs.append(parsed)

        logger.info("Collected %s jobs so far", len(jobs))
        if len(jobs) >= min_jobs:
            break
        time.sleep(REQUEST_DELAY_SECONDS)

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
    save_json("microsoft_jobs.json", jobs)
    upsert_combined_output(jobs, COMPANY)


if __name__ == "__main__":
    main()
