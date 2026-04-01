import requests

URL = "https://www.atlassian.com/company/careers/details/15526"


def main() -> None:
    html = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30).text
    idx = html.find("JobPosting")
    print("idx", idx)
    if idx != -1:
        print(html[max(0, idx - 700): idx + 1500])


if __name__ == "__main__":
    main()
