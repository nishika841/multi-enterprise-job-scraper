import requests

HOSTS = [
    "wellsfargo.wd1.myworkdayjobs.com",
    "wellsfargo.wd3.myworkdayjobs.com",
    "wellsfargo.wd5.myworkdayjobs.com",
    "wellsfargo.wd103.myworkdayjobs.com",
    "wf.wd1.myworkdayjobs.com",
    "wf.wd3.myworkdayjobs.com",
    "wf.wd5.myworkdayjobs.com",
    "wf.wd103.myworkdayjobs.com",
    "careers.wd1.myworkdayjobs.com",
    "careers.wd3.myworkdayjobs.com",
]

SITES = [
    "External",
    "External_Career_Site",
    "WF-External",
    "WellsFargoCareers",
    "Careers",
    "en-US/External",
    "en-US/External_Career_Site",
    "en-US/WF-External",
    "en-US/WellsFargoCareers",
    "en-US/Careers",
]


def main() -> None:
    for host in HOSTS:
        for site in SITES:
            url = f"https://{host}/{site}"
            try:
                resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
                if resp.status_code in (200, 301, 302, 401, 403):
                    print(resp.status_code, url, "len", len(resp.text))
            except Exception:
                pass


if __name__ == "__main__":
    main()
