import itertools

import requests


def main() -> None:
    session = requests.Session()
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0",
    }
    payload = {
        "appliedFacets": {},
        "limit": 1,
        "offset": 0,
        "searchText": "",
    }

    hosts = [
        "wellsfargo.wd1.myworkdayjobs.com",
        "wellsfargo.wd5.myworkdayjobs.com",
        "wellsfargo.wd3.myworkdayjobs.com",
        "wellsfargo.wd103.myworkdayjobs.com",
    ]
    tenants = ["wellsfargo", "wells", "wf", "wellsfargocareers", "wells_fargo"]
    sites = [
        "External",
        "External_Career_Site",
        "WF-External",
        "Careers",
        "WellsFargoCareers",
        "wellsfargocareers",
        "en-US",
        "jobs",
    ]

    for host, tenant, site in itertools.product(hosts, tenants, sites):
        url = f"https://{host}/wday/cxs/{tenant}/{site}/jobs"
        try:
            resp = session.post(url, headers=headers, json=payload, timeout=20)
            if resp.status_code in (200, 400, 401, 403):
                print(resp.status_code, url)
        except Exception:
            pass


if __name__ == "__main__":
    main()
