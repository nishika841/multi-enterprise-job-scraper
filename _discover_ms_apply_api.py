import re
import urllib.parse as up

import requests

URL = "https://apply.careers.microsoft.com/careers?query=software&start=0&pid=&sort_by=match"

KEYWORDS = [
    "api",
    "graphql",
    "search",
    "job",
    "requisition",
    "opening",
    "careers",
    "eightfold",
]


def main() -> None:
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0"})
    html = session.get(URL, timeout=30).text

    script_srcs = re.findall(r'<script[^>]+src="([^"]+)"', html)
    script_urls = [up.urljoin(URL, src) for src in script_srcs]
    print("scripts", len(script_urls))
    for s in script_urls:
        print("SCRIPT", s)

    for script_url in script_urls:
        try:
            js = session.get(script_url, timeout=40).text
        except Exception as exc:
            print("ERR", script_url, type(exc).__name__)
            continue

        lower = js.lower()
        if any(k in lower for k in KEYWORDS):
            print("\nHIT", script_url, "len", len(js))
            for key in ["api", "graphql", "search", "requisition", "careers", "eightfold"]:
                if key in lower:
                    print(" key", key)

            patterns = [
                r"https://[^\"'\s]+",
                r"/api/[^\"'\s]+",
                r"/careers/[^\"'\s]+",
                r"/job[^\"'\s]*",
                r"requisition[^\"'\s]{0,80}",
            ]
            found = set()
            for p in patterns:
                for m in re.findall(p, js, re.IGNORECASE):
                    if any(x in m.lower() for x in ["api", "search", "job", "career", "requisition", "graphql", "eightfold"]):
                        found.add(m)
            for item in sorted(found)[:60]:
                print("  ", item)


if __name__ == "__main__":
    main()
