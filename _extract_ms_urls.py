import re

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

    html = driver.page_source
    print("len", len(html))

    urls = sorted(set(re.findall(r"https?://[^\"'\s<>]+", html)))
    print("url_count", len(urls))
    for u in urls:
        l = u.lower()
        if any(k in l for k in ["api", "search", "career", "job", "gcsservices", "apply.careers", "microsoft.com/v2", "json"]):
            print(u)

    scripts = sorted(set(re.findall(r'<script[^>]+src="([^"]+)"', html)))
    print("scripts", len(scripts))
    for s in scripts:
        print(s)

    driver.quit()


if __name__ == "__main__":
    main()
