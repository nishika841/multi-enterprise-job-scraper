import re
import urllib.parse as up

import requests

URL = "https://accenture.wd103.myworkdayjobs.com/en-US/AccentureCareers"


def main() -> None:
    html = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30).text
    srcs = re.findall(r'<script[^>]+src="([^"]+)"', html)
    print(f"scripts: {len(srcs)}")
    for src in srcs:
        print(up.urljoin(URL, src))


if __name__ == "__main__":
    main()
