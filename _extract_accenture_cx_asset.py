import re
import urllib.parse as up

import requests

URL = "https://accenture.wd103.myworkdayjobs.com/en-US/AccentureCareers"
BASE = "https://accenture.wd103.myworkdayjobs.com"


def main() -> None:
    html = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30).text

    cdn_origin = BASE
    m = re.search(r"var\s+cdnOrigin\s*=\s*'([^']+)'", html)
    if m and m.group(1).strip():
        candidate = m.group(1).strip()
        if candidate not in {"https://", "http://"}:
            cdn_origin = candidate

    print("cdnOrigin:", cdn_origin)

    assets = [
        up.urljoin(cdn_origin, "/wday/asset/candidate-experience-jobs/cx-jobs.min.js"),
        up.urljoin(cdn_origin, "/wday/asset/candidate-experience-jobs/cx-jobs-ie.min.js"),
    ]

    js = ""
    for asset_url in assets:
        response = requests.get(asset_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
        print("asset:", asset_url, "status", response.status_code, "len", len(response.text))
        if response.status_code == 200 and len(response.text) > 1000:
            js = response.text
            break

    if not js:
        print("No usable cx-jobs asset fetched")
        return

    patterns = [
        r"https://[^\"']+/wday/cxs/[^\"']+/jobs",
        r"/wday/cxs/[^\"']+/jobs",
        r"wday/cxs/[^\"']+",
    ]

    found = set()
    for pattern in patterns:
        for m in re.findall(pattern, js):
            found.add(m)

    print("matches:", len(found))
    for item in sorted(found):
        print(item)


if __name__ == "__main__":
    main()
