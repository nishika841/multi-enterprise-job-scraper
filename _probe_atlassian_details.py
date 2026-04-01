import re

import requests

LIST_URL = "https://www.atlassian.com/company/careers/all-jobs"


def strip_html(text: str) -> str:
    text = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def main() -> None:
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0"})

    html = session.get(LIST_URL, timeout=30).text
    links = sorted(set(re.findall(r"https://www\.atlassian\.com/company/careers/details/\d+", html)))
    print("detail_links", len(links))
    if not links:
        return

    detail_url = links[0]
    detail_html = session.get(detail_url, timeout=30).text
    print("detail", detail_url, "len", len(detail_html))

    title_m = re.search(r"<h1[^>]*>(.*?)</h1>", detail_html, flags=re.IGNORECASE | re.DOTALL)
    print("title", strip_html(title_m.group(1)) if title_m else "")

    loc_m = re.search(r"Location</[^>]+>\s*<[^>]+>(.*?)</", detail_html, flags=re.IGNORECASE | re.DOTALL)
    print("location", strip_html(loc_m.group(1)) if loc_m else "")

    body_text = strip_html(detail_html)
    print("contains responsibilities", "responsibil" in body_text.lower())
    print("snippet", body_text[:1200])


if __name__ == "__main__":
    main()
