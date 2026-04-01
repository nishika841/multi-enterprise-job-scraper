import requests

SEARCH_PAGE = "https://apply.careers.microsoft.com/careers?query=software&start=0&pid=&sort_by=match"
API_URL = "https://apply.careers.microsoft.com/api/pcsx/search"


def main() -> None:
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0"})

    home = session.get(SEARCH_PAGE, timeout=30)
    print("home", home.status_code)

    tests = [
        {"domain": "microsoft.com"},
        {"domain": "microsoft.com", "query": "software", "start": 0},
        {"domain": "microsoft.com", "q": "software", "start": 0, "count": 20},
        {"domain": "microsoft.com", "query": "", "start": 0, "size": 20},
        {"domain": "microsoft.com", "query": "", "offset": 0, "limit": 20},
    ]

    for params in tests:
        response = session.get(
            API_URL,
            params=params,
            headers={
                "Accept": "application/json",
                "X-Requested-With": "XMLHttpRequest",
                "Referer": SEARCH_PAGE,
            },
            timeout=40,
        )
        print("params", params, "status", response.status_code, "len", len(response.text))
        print(response.text[:500])


if __name__ == "__main__":
    main()
