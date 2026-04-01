import re

import requests

URL = "https://www.atlassian.com/company/careers/details/15526"


def main() -> None:
    html = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30).text
    for key in [
        "postingTeam",
        "postingLocation",
        "postingCommitment",
        "postingApplyUrl",
        "global-nav--wac__button--primary",
        "imkt.components.JobPostingDetails",
        "job-description",
        "jobDescription",
    ]:
        print(key, html.find(key))

    m = re.search(r'"postingTeam":"([^"]*)"', html)
    print("team", m.group(1) if m else "")
    m = re.search(r'"postingLocation":"([^"]*)"', html)
    print("location", m.group(1) if m else "")
    m = re.search(r'"postingCommitment":"([^"]*)"', html)
    print("commitment", m.group(1) if m else "")
    m = re.search(r'"postingApplyUrl":"([^"]*)"', html)
    print("apply", m.group(1) if m else "")

    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", html, flags=re.IGNORECASE | re.DOTALL)
    print("h1", (re.sub(r"<[^>]+>", " ", h1.group(1)).strip() if h1 else ""))


if __name__ == "__main__":
    main()
