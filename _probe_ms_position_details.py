import requests

SEARCH_PAGE = "https://apply.careers.microsoft.com/careers?query=software&start=0&pid=&sort_by=match"
SEARCH_API = "https://apply.careers.microsoft.com/api/pcsx/search"
DETAIL_API = "https://apply.careers.microsoft.com/api/pcsx/position_details"


def main() -> None:
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0"})
    session.get(SEARCH_PAGE, timeout=30)

    data = session.get(SEARCH_API, params={"domain": "microsoft.com"}, timeout=30).json()
    positions = data.get("data", {}).get("positions", [])
    print("positions", len(positions))
    if not positions:
        return

    p = positions[0]
    pid = p.get("id")
    print("pid", pid, "name", p.get("name"))

    for params in [
        {"domain": "microsoft.com", "position_id": pid},
        {"domain": "microsoft.com", "pid": pid},
        {"position_id": pid},
        {"pid": pid},
    ]:
        r = session.get(DETAIL_API, params=params, timeout=40)
        print("params", params, "status", r.status_code, "len", len(r.text))
        print(r.text[:600])


if __name__ == "__main__":
    main()
