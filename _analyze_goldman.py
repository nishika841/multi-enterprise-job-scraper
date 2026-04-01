import re
import requests

url = "https://www.goldmansachs.com/careers/"
text = requests.get(url, timeout=40).text
lower = text.lower()
for key in ["greenhouse", "lever", "workday", "ashby", "graphql", "jobs", "api", "search"]:
    print(key, lower.count(key))

json_urls = sorted(set(re.findall(r"https://[^\"'\s>]+\.json", text, flags=re.IGNORECASE)))
print("json_url_count", len(json_urls))
for u in json_urls[:30]:
    print(u)

open("_goldman_careers.html", "w", encoding="utf-8").write(text)
print("saved _goldman_careers.html")
