import re

import requests

URL = "https://www.atlassian.com/company/careers/details/15526"


def main() -> None:
    html = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30).text
    print("JobPosting idx", html.find("JobPosting"))
    blocks = re.findall(r"<script[^>]+type=\"application/ld\+json\"[^>]*>([\s\S]*?)</script>", html, flags=re.IGNORECASE)
    print("jsonld blocks", len(blocks))
    for i, block in enumerate(blocks, 1):
        print("--- block", i, "len", len(block))
        print(block[:1200])


if __name__ == "__main__":
    main()
