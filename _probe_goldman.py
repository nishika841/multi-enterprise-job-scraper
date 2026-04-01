from selenium import webdriver
from selenium.webdriver import ChromeOptions
import re, time

o = ChromeOptions()
o.add_argument('--disable-blink-features=AutomationControlled')
d = webdriver.Chrome(options=o)
d.get('https://higher.gs.com/jobs')
time.sleep(8)
src = d.page_source
print('len', len(src))
for p in [r'https://[^\"\'\s>]+', r'/[^\"\'\s>]*job[^\"\'\s>]*', r'/[^\"\'\s>]*api[^\"\'\s>]*']:
    m = sorted(set(re.findall(p, src, re.I)))
    print('PAT', p, 'count', len(m))
    for item in m[:40]:
        print(item)
    print('---')
print('title', d.title)
print('url', d.current_url)
d.quit()
