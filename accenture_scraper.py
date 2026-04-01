import json
import logging
import re
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional

import requests

COMPANY = "Accenture"
MIN_JOBS = 20
PAGE_SIZE = 20
REQUEST_DELAY_SECONDS = 1.2
MAX_PAGES = 25

# Candidate Workday CXS endpoints for Accenture. We try each until one responds as expected.
CANDIDATE_ENDPOINTS = [
    "https://accenture.wd103.myworkdayjobs.com/wday/cxs/accenture/AccentureCareers/jobs",
    "https://accenture.wd103.myworkdayjobs.com/wday/cxs/accenture/accenturecareers/jobs",
    "https://accenture.wd3.myworkdayjobs.com/wday/cxs/accenturecareers/Careers/jobs",
    "https://accenture.wd3.myworkdayjobs.com/wday/cxs/accenturecareers/AccentureCareers/jobs",
    "https://accenture.wd103.myworkdayjobs.com/wday/cxs/accenturecareers/Careers/jobs",
]

SKILL_KEYWORDS = [
    "python", "java", "javascript", "typescript", "sql", "nosql", "aws", "azure", "gcp",
    "docker", "kubernetes", "react", "angular", "node", "spark", "hadoop", "airflow",
    "tensorflow", "pytorch", "machine learning", "nlp", "llm", "genai", "tableau", "power bi",
    "linux", "git", "rest", "graphql", "microservices", "ci/cd", "devops", "salesforce",
    "sap", "workday", "servicenow", "snowflake", "databricks",
]


def get_logger() -> logging.Logger:
    logger = logging.getLogger("accenture_scraper")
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
    if "on-site" in t or "onsite" in t or "in office" in t:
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


def select_endpoint(session: requests.Session, logger: logging.Logger) -> Optional[str]:
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0 Safari/537.36",
    }
    payload = {
        "appliedFacets": {},
        "limit": 1,
        "offset": 0,
        "searchText": "",
    }

    for endpoint in CANDIDATE_ENDPOINTS:
        try:
            resp = session.post(endpoint, headers=headers, json=payload, timeout=25)
            if resp.status_code != 200:
                logger.info("Endpoint rejected %s with status %s", endpoint, resp.status_code)
                continue
            data = resp.json()
            if any(k in data for k in ["jobPostings", "total", "totalCount"]):
                logger.info("Using endpoint: %s", endpoint)
                return endpoint
            logger.info("Endpoint did not return expected shape: %s", endpoint)
        except Exception as exc:
            logger.info("Endpoint probe failed for %s: %s", endpoint, exc)
    return None


def parse_listing(base_url: str, item: dict) -> dict:
    title = clean_text(item.get("title") or item.get("externalPath") or item.get("bulletFields", [""])[0])
    location = clean_text(item.get("locationsText") or item.get("location") or "Unknown")
    business_unit = clean_text(item.get("jobFamilyGroup") or item.get("jobFamily") or "Unknown")

    description = clean_text(
        item.get("description")
        or item.get("shortDescription")
        or item.get("postedOn")
        or ""
    )

    ext_path = item.get("externalPath") or ""
    apply_url = f"{base_url.rstrip('/')}{ext_path}" if ext_path.startswith("/") else ext_path

    combined_text = " ".join([title, location, business_unit, description])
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

    session = requests.Session()
    endpoint = select_endpoint(session, logger)
    if not endpoint:
        raise RuntimeError("Could not resolve a valid Accenture Workday endpoint.")

    base_url = endpoint.split("/wday/")[0]
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0 Safari/537.36",
    }

    jobs: List[dict] = []
    seen_urls = set()

    for page in range(MAX_PAGES):
        offset = page * PAGE_SIZE
        payload = {
            "appliedFacets": {},
            "limit": PAGE_SIZE,
            "offset": offset,
            "searchText": "",
        }

        logger.info("Fetching page %s offset=%s", page + 1, offset)
        resp = session.post(endpoint, headers=headers, json=payload, timeout=30)
        if resp.status_code != 200:
            logger.warning("Page fetch failed with status=%s", resp.status_code)
            break

        data = resp.json()
        postings = data.get("jobPostings", [])
        if not postings:
            logger.info("No more postings returned; stopping pagination")
            break

        for item in postings:
            parsed = parse_listing(base_url, item)
            if parsed.get("title") in {"", "Unknown"} or not parsed.get("apply_url"):
                continue
            key = parsed.get("apply_url") or parsed.get("title")
            if key in seen_urls:
                continue
            seen_urls.add(key)
            jobs.append(parsed)

        logger.info("Collected %s jobs so far", len(jobs))
        if len(jobs) >= min_jobs:
            break
        time.sleep(REQUEST_DELAY_SECONDS)

    logger.info("Finished %s scraper with %s jobs", COMPANY, len(jobs))
    return jobs[:max(min_jobs, len(jobs))]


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
    seen = set()
    for item in combined:
        key = (
            item.get("company"),
            item.get("apply_url") or "",
            item.get("title") or "",
        )
        if key in seen:
            continue
        seen.add(key)
        deduped.append(item)
    save_json("jobs_output.json", deduped)


def main() -> None:
    jobs = scrape_jobs(MIN_JOBS)
    save_json("accenture_jobs.json", jobs)
    upsert_combined_output(jobs, COMPANY)


if __name__ == "__main__":
    main()
