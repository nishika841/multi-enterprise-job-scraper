import re

import requests

URL = "https://apply.careers.microsoft.com/careers?query=software&start=0&pid=&sort_by=match"


def main() -> None:
    html = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30).text
    print("len", len(html))

    links = sorted(set(re.findall(r'href="([^"]+)"', html, flags=re.IGNORECASE)))
    print("links", len(links))
    for link in links:
        if any(k in link.lower() for k in ["job", "requisition", "career", "details", "apply.careers.microsoft.com/careers/"]):
            print(link)

    print("--- url patterns ---")
    patterns = [
        r"https://apply\.careers\.microsoft\.com/careers/[^\"'\s<]+",
        r"/careers/[^\"'\s<]+",
        r"requisitionId[^,\}\]]+",
        r"jobTitle[^,\}\]]+",
        r"jobLocation[^,\}\]]+",
    ]
    for pattern in patterns:
        matches = re.findall(pattern, html, re.IGNORECASE)
        print(pattern, len(matches))
        print(matches[:10])


if __name__ == "__main__":
    main()
