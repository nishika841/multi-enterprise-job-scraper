import requests

URL = "https://www.atlassian.com/company/careers/details/15526"


def main() -> None:
    response = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    html = response.text
    print(response.status_code, "len", len(html))
    for key in [
        "<h1",
        "location",
        "team anywhere",
        "responsibilities",
        "qualifications",
        "apply",
        "job description",
    ]:
        print(key, html.lower().find(key))
    print(html[:700])


if __name__ == "__main__":
    main()
