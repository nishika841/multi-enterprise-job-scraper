from selenium import webdriver
from selenium.webdriver import ChromeOptions
from selenium.webdriver.common.by import By
import time

opts = ChromeOptions()
opts.add_argument('--disable-blink-features=AutomationControlled')
d = webdriver.Chrome(options=opts)
d.get('https://higher.gs.com/results?page=1&sort=RELEVANCE')
time.sleep(12)
links = set()
for a in d.find_elements(By.CSS_SELECTOR, "a[href*='/roles/']"):
    href = (a.get_attribute('href') or '').strip()
    if href:
        links.add(href)
print('count', len(links))
for u in sorted(links)[:40]:
    print(u)
print('title', d.title)
print('url', d.current_url)
d.quit()
