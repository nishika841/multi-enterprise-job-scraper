import re
import sys

import requests

url = sys.argv[1] if len(sys.argv) > 1 else "https://higher.gs.com/jobs"
resp = requests.get(url, timeout=30)
print("status", resp.status_code)
text = resp.text
print("len", len(text))
print("title snippet", text[:200].replace("\n", " "))

for pattern in [
    r"https://[^\"'\s>]+",
    r"/[^\"'\s>]*job[^\"'\s>]*",
    r"/[^\"'\s>]*api[^\"'\s>]*",
]:
    matches = sorted(set(re.findall(pattern, text, flags=re.IGNORECASE)))
    print("PAT", pattern, "count", len(matches))
    for item in matches[:50]:
        print(item)
    print("---")
