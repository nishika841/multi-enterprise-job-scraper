import json
import requests

query = '''
query GetRoles($searchQueryInput: RoleSearchQueryInput!) {
  roleSearch(searchQueryInput: $searchQueryInput) {
    totalCount
    items {
      roleId
      jobTitle
      division
      locations { city state country primary }
      externalSource { sourceId }
      skills
    }
  }
}
'''

variables = {
    "searchQueryInput": {
        "page": {"pageSize": 20, "pageNumber": 0},
        "sort": {"sortStrategy": "RELEVANCE"},
        "filters": [],
        "experiences": ["EARLY_CAREER", "PROFESSIONAL"],
        "searchTerm": "",
    }
}

endpoints = [
    "https://higher.gs.com/graphql",
    "https://higher.gs.com/api/graphql",
    "https://higher.gs.com/api",
    "https://higher.gs.com/gql",
    "https://higher.gs.com/gateway/graphql",
]

headers = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "Origin": "https://higher.gs.com",
    "Referer": "https://higher.gs.com/results?page=1&sort=RELEVANCE",
    "User-Agent": "Mozilla/5.0",
}

for ep in endpoints:
    try:
        resp = requests.post(ep, headers=headers, json={"query": query, "variables": variables}, timeout=30)
        print("EP", ep, "->", resp.status_code, resp.headers.get("content-type"))
        print(resp.text[:400].replace("\n", " "))
    except Exception as exc:
        print("EP", ep, "->", type(exc).__name__, exc)
    print("---")
