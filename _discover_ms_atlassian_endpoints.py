import re
import urllib.parse as up

import requests

TARGETS = {
    "microsoft": "https://jobs.careers.microsoft.com/global/en/search",
    "atlassian": "https://www.atlassian.com/company/careers/all-jobs",
}


def extract_scripts(base_url: str, html: str) -> list[str]:
    srcs = re.findall(r'<script[^>]+src="([^"]+)"', html)
    return [up.urljoin(base_url, src) for src in srcs]


def main() -> None:
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0"})

    for name, url in TARGETS.items():
        print("=" * 80)
        print(name, url)
        html = session.get(url, timeout=30).text
        print("html_len", len(html))

        scripts = extract_scripts(url, html)
        print("scripts", len(scripts))

        hits = []
        for script_url in scripts[:50]:
            try:
                js = session.get(script_url, timeout=30).text
            except Exception:
                continue
            lower = js.lower()
            if any(k in lower for k in ["gcsservices", "api/v1/search", "boards-api", "greenhouse", "lever", "jobs", "workday", "graphql"]):
                snippet_keys = [k for k in ["gcsservices", "api/v1/search", "boards-api", "greenhouse", "lever", "workday", "graphql"] if k in lower]
                hits.append((script_url, snippet_keys, len(js)))
                print("hit", script_url, snippet_keys, "len", len(js))

                # Print first few endpoint-like strings found.
                patterns = [
                    r"https://[^\"'\s]+",
                    r"/api/[^\"'\s]+",
                    r"/wday/[^\"'\s]+",
                ]
                found = set()
                for p in patterns:
                    for m in re.findall(p, js):
                        if any(x in m.lower() for x in ["search", "job", "career", "board", "graphql", "gcsservices", "greenhouse", "lever", "workday"]):
                            found.add(m)
                for item in sorted(found)[:20]:
                    print("  ", item)

        print("total hits", len(hits))


if __name__ == "__main__":
    main()
