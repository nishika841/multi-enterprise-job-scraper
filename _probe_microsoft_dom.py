from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time


def main() -> None:
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-blink-features=AutomationControlled")

    driver = webdriver.Chrome(options=options)
    driver.get("https://jobs.careers.microsoft.com/global/en/search")
    time.sleep(12)

    print("title", driver.title)
    print("url", driver.current_url)

    anchors = driver.find_elements("tag name", "a")
    hrefs = []
    for a in anchors:
        href = a.get_attribute("href")
        if href:
            hrefs.append(href)

    hits = sorted(set(
        h for h in hrefs
        if any(k in h.lower() for k in ["/job/", "requisition", "/details/", "global/en/job"])
    ))

    print("anchor_count", len(anchors))
    print("href_count", len(hrefs))
    print("jobish_href_count", len(hits))
    for h in hits[:80]:
        print(h)

    page = driver.page_source.lower()
    for key in ["gcsservices", "api/v1/search", "searchresult", "requisition", "job card", "job-card"]:
        print(key, page.find(key))

    driver.quit()


if __name__ == "__main__":
    main()
