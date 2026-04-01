import re

import requests

URL = "https://apply.careers.microsoft.com/careers/join"


def main() -> None:
    html = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30).text
    print("len", len(html))

    for key in [
        "search jobs",
        "/search",
        "job search",
        "gcsservices",
        "api/v1/search",
        "graphql",
        "requisition",
        "jobdetails",
        "talent network",
    ]:
        print(key, html.lower().find(key))

    links = sorted(set(re.findall(r'href="([^"]+)"', html, flags=re.IGNORECASE)))
    print("links", len(links))
    for link in links:
        if any(x in link.lower() for x in ["search", "job", "career", "requisition", "position"]):
            print(link)


if __name__ == "__main__":
    main()
