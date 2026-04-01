import re

import requests


URLS = [
	"https://accenture.wd3.myworkdayjobs.com/AccentureCareers",
	"https://accenture.wd3.myworkdayjobs.com/Careers",
	"https://accenture.wd3.myworkdayjobs.com/en-US/Careers",
	"https://accenture.wd3.myworkdayjobs.com/en-US/AccentureCareers",
	"https://accenture.wd103.myworkdayjobs.com/Careers",
	"https://accenture.wd103.myworkdayjobs.com/en-US/Careers",
	"https://accenture.wd103.myworkdayjobs.com/en-US/AccentureCareers",
]


def main() -> None:
	session = requests.Session()
	headers = {"User-Agent": "Mozilla/5.0"}

	endpoint_pattern = re.compile(r"https://[^\"']*?/wday/cxs/[^\"']*?/jobs")
	relative_pattern = re.compile(r"/wday/cxs/[^\"']*?/jobs")

	for url in URLS:
		try:
			response = session.get(url, headers=headers, timeout=30)
			text = response.text
			abs_matches = sorted(set(endpoint_pattern.findall(text)))
			rel_matches = sorted(set(relative_pattern.findall(text)))

			print(f"URL {url}")
			print(f"  status: {response.status_code}")
			print(f"  absolute matches: {len(abs_matches)}")
			for match in abs_matches[:10]:
				print(f"    {match}")
			print(f"  relative matches: {len(rel_matches)}")
			for match in rel_matches[:10]:
				print(f"    {match}")
		except Exception as exc:
			print(f"URL {url}")
			print(f"  error: {type(exc).__name__}: {exc}")


if __name__ == "__main__":
	main()
