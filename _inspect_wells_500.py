import re

import requests

URLS = [
    "https://wellsfargo.wd1.myworkdayjobs.com/en-US/WF-External",
    "https://wellsfargo.wd1.myworkdayjobs.com/en-US/External_Career_Site",
    "https://wellsfargo.wd5.myworkdayjobs.com/en-US/External",
]


def main() -> None:
    for url in URLS:
        text = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=25).text
        print("URL:", url)
        print("LEN:", len(text))

        pattern = re.compile(r"maintenancePageUrl\s*:\s*\"([^\"]+)\"")
        matches = pattern.findall(text)
        print("maintenancePageUrl matches:", matches[:3])

        if matches:
            for m in matches[:3]:
                ts = re.findall(r"[?&]t=([^&]+)&s=([^&]+)", m)
                if ts:
                    print("tenant/site:", ts[0])

        idx = text.find("maintenancePageUrl")
        if idx != -1:
            print(text[max(0, idx - 220): idx + 400])
        print("-" * 60)


if __name__ == "__main__":
    main()
