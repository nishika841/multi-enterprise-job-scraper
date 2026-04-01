import json
import logging
import random
import re
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional

from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver import ChromeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

COMPANY = "Goldman Sachs"
MIN_JOBS = 20
LISTING_URL = "https://higher.gs.com/results?page=1&sort=RELEVANCE"
MAX_SCROLL_ROUNDS = 35
PAGE_DELAY_RANGE = (1.5, 3.2)
DETAIL_DELAY_RANGE = (1.2, 2.2)

SKILL_KEYWORDS = [
    "python", "java", "javascript", "typescript", "sql", "nosql", "aws", "azure", "gcp",
    "docker", "kubernetes", "react", "angular", "node", "c++", "linux", "git", "rest",
    "machine learning", "nlp", "llm", "tensorflow", "pytorch", "ci/cd", "devops", "risk",
    "compliance", "finance", "banking", "microservices", "spark", "hadoop", "tableau", "power bi",
]


def get_logger() -> logging.Logger:
    logger = logging.getLogger("goldman_scraper")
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


def sleep_jitter(bounds: tuple) -> None:
    time.sleep(random.uniform(bounds[0], bounds[1]))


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


def build_driver() -> webdriver.Chrome:
    options = ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
    )

    driver = webdriver.Chrome(options=options)
    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {"source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"},
    )
    return driver


def handle_cookie_and_gate(driver: webdriver.Chrome, logger: logging.Logger) -> None:
    # Best-effort anti-bot/cookie gate handling.
    buttons = driver.find_elements(By.CSS_SELECTOR, "button, a")
    for btn in buttons:
        try:
            text = clean_text(btn.text).lower()
            if not any(t in text for t in ["accept", "i agree", "continue", "allow all"]):
                continue
            try:
                driver.execute_script("arguments[0].click();", btn)
                sleep_jitter((0.7, 1.4))
                logger.info("Clicked gate/cookie button: %s", text)
                break
            except Exception:
                continue
        except Exception:
            continue


def collect_listing_urls(driver: webdriver.Chrome, logger: logging.Logger, min_jobs: int) -> List[str]:
    wait = WebDriverWait(driver, 30)
    driver.get(LISTING_URL)

    try:
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    except TimeoutException:
        logger.warning("Goldman listing page did not load as expected")

    sleep_jitter((2.0, 3.0))
    handle_cookie_and_gate(driver, logger)

    urls = set()
    last_height = 0

    for round_no in range(1, MAX_SCROLL_ROUNDS + 1):
        anchors = driver.find_elements(By.CSS_SELECTOR, "a[href*='/roles/'], a[href*='higher.gs.com/results']")
        for a in anchors:
            href = (a.get_attribute("href") or "").strip()
            if href.startswith("http") and "/roles/" in href:
                urls.add(href)

        logger.info("Scroll round %s collected %s candidate urls", round_no, len(urls))
        if len(urls) >= min_jobs:
            break

        driver.execute_script("window.scrollBy(0, Math.floor(window.innerHeight * 0.85));")
        sleep_jitter(PAGE_DELAY_RANGE)

        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            buttons = driver.find_elements(By.CSS_SELECTOR, "button, a")
            for btn in buttons:
                label = clean_text(btn.text).lower()
                if any(token in label for token in ["load more", "show more", "next"]):
                    try:
                        driver.execute_script("arguments[0].click();", btn)
                        sleep_jitter(PAGE_DELAY_RANGE)
                        break
                    except Exception:
                        continue
            else:
                logger.info("No additional listing content detected; stopping scroll")
                break
        last_height = new_height

    return list(urls)


def first_text(driver: webdriver.Chrome, selectors: List[str]) -> str:
    for selector in selectors:
        elements = driver.find_elements(By.CSS_SELECTOR, selector)
        for element in elements:
            text = clean_text(element.text)
            if text:
                return text
    return ""


def all_text(driver: webdriver.Chrome, selectors: List[str]) -> str:
    chunks = []
    for selector in selectors:
        for element in driver.find_elements(By.CSS_SELECTOR, selector):
            text = clean_text(element.text)
            if text:
                chunks.append(text)
    return clean_text("\n".join(chunks))


def scrape_job_detail(driver: webdriver.Chrome, url: str, logger: logging.Logger) -> Optional[dict]:
    wait = WebDriverWait(driver, 20)

    try:
        driver.get(url)
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        sleep_jitter(DETAIL_DELAY_RANGE)

        title = first_text(driver, ["h1", "[data-automation-id='jobPostingHeader']", "[class*='title']"])
        location = first_text(driver, ["[data-automation-id='locations']", "[class*='location']"])
        description = all_text(
            driver,
            [
                "[data-automation-id='jobPostingDescription']",
                "main",
                "article",
                "section",
            ],
        )
        business_unit = first_text(driver, ["[class*='business']", "[class*='division']", "[class*='team']"])

        if not title:
            title = "Unknown"
        if not location:
            location = "Unknown"
        if not business_unit:
            business_unit = "Unknown"

        combined_text = " ".join([title, location, business_unit, description])
        skills = extract_skills(description or combined_text)

        return {
            "title": title,
            "company": COMPANY,
            "location": location,
            "work_mode": detect_work_mode(combined_text),
            "seniority": detect_seniority(combined_text),
            "business_unit": business_unit,
            "required_skills": skills["required_skills"],
            "preferred_skills": skills["preferred_skills"],
            "description": description,
            "apply_url": url,
            "scraped_at": iso_now(),
        }
    except Exception as exc:
        logger.warning("Failed detail scrape %s: %s", url, exc)
        return None


def scrape_jobs(min_jobs: int = MIN_JOBS) -> List[dict]:
    logger = get_logger()
    logger.info("Starting %s scraper", COMPANY)

    driver = build_driver()
    jobs: List[dict] = []

    try:
        urls = collect_listing_urls(driver, logger, min_jobs)
        logger.info("Collected %s detail urls", len(urls))

        for idx, url in enumerate(urls, start=1):
            item = scrape_job_detail(driver, url, logger)
            if item:
                jobs.append(item)
            logger.info("Processed detail %s/%s; jobs=%s", idx, len(urls), len(jobs))
            if len(jobs) >= min_jobs:
                break
    finally:
        driver.quit()

    logger.info("Finished %s scraper with %s jobs", COMPANY, len(jobs))
    return jobs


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
    save_json("goldman_jobs.json", jobs)
    upsert_combined_output(jobs, COMPANY)


if __name__ == "__main__":
    main()
