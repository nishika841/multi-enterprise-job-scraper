from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time


def main() -> None:
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-blink-features=AutomationControlled")

    driver = webdriver.Chrome(options=options)
    driver.get("https://careers.microsoft.com/v2/global/en/home.html")
    time.sleep(10)

    print("title", driver.title)
    print("url", driver.current_url)

    hrefs = []
    for a in driver.find_elements("tag name", "a"):
        href = a.get_attribute("href")
        text = (a.text or "").strip()
        if href:
            hrefs.append((href, text))

    print("links", len(hrefs))
    for href, text in hrefs:
        h = href.lower()
        if any(k in h for k in ["search", "job", "career", "openings", "positions", "results", "vacancies", "requisition"]):
            print(href, "|", text)

    driver.quit()


if __name__ == "__main__":
    main()
