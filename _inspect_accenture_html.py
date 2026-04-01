import re

import requests

URL = "https://accenture.wd103.myworkdayjobs.com/en-US/AccentureCareers"


def main() -> None:
    text = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30).text
    print("length:", len(text))

    patterns = ["/wday/cxs/", "myworkdayjobs.com/wday/", "jobPostings", "searchText", "/jobs"]
    lower = text.lower()
    for pattern in patterns:
        print(pattern, lower.find(pattern.lower()))

    print("--- cxs snippets ---")
    for match in re.finditer(r"[^\n]{0,100}wday[^\n]{0,220}", text, re.IGNORECASE):
        print(match.group(0).strip())


if __name__ == "__main__":
    main()
