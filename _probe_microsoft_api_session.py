import requests

PAGE_URL = "https://jobs.careers.microsoft.com/global/en/search"
API_URL = "https://gcsservices.careers.microsoft.com/search/api/v1/search"


PAYLOADS = [
    {
        "searchText": "",
        "location": [],
        "experience": [],
        "profession": [],
        "roleType": [],
        "people": [],
        "programAndTechnologies": [],
        "isRemote": False,
        "enhanced": True,
        "limit": 20,
        "offset": 0,
        "language": "en_us",
        "lcid": 1033,
    },
    {
        "searchText": "",
        "limit": 20,
        "offset": 0,
        "language": "en_us",
        "lcid": 1033,
    },
    {
        "searchText": "",
        "jobFamilyGroup": [],
        "profession": [],
        "roleType": [],
        "org": [],
        "location": [],
        "isRemote": False,
        "limit": 20,
        "offset": 0,
        "language": "en_us",
        "lcid": 1033,
    },
]


PARAM_SETS = [
    {},
    {"l": "en_us", "pg": 1, "pgSz": 20, "o": "Relevance", "flt": "true"},
]


def main() -> None:
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0"})

    front = session.get(PAGE_URL, timeout=30)
    print("front", front.status_code, "cookies", session.cookies.get_dict())

    for params in PARAM_SETS:
        for i, payload in enumerate(PAYLOADS, 1):
            headers = {
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0",
                "Origin": "https://jobs.careers.microsoft.com",
                "Referer": PAGE_URL,
            }
            try:
                resp = session.post(API_URL, params=params, json=payload, headers=headers, timeout=40)
                print("params", params, "payload", i, "status", resp.status_code, "len", len(resp.text))
                print(resp.text[:300])
            except Exception as exc:
                print("params", params, "payload", i, "ERR", type(exc).__name__, exc)


if __name__ == "__main__":
    main()
