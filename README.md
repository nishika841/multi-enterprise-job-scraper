# Job Scrapers

This project contains one Python scraper per company and a merged output file.

## Included Scraper Files

- `accenture_scraper.py`
- `apple_scraper.py`
- `goldman_scraper.py`
- `wellsfargo_scraper.py`
- `microsoft_scraper.py`
- `atlassian_scraper.py`

## Requirements

- Python 3.10+
- Google Chrome installed (for Selenium-based scrapers)

## Install Dependencies

Run from this folder:

```bash
pip install requests selenium
```

## Run Each Scraper

Run any scraper individually:

```bash
python accenture_scraper.py
python apple_scraper.py
python goldman_scraper.py
python wellsfargo_scraper.py
python microsoft_scraper.py
python atlassian_scraper.py
```

Each run appends/merges records into `jobs_output.json` with deduplication.

## Outputs

- `jobs_output.json`: merged records across all companies.
- `run_log.txt`: execution logs from recent runs.
- `<company>_jobs.json`: per-company output files.

## Notes

- Workday/API endpoints can change; if an endpoint starts failing, update the candidate endpoint list in the corresponding scraper.
- Selenium-based scrapers (`apple_scraper.py`, `goldman_scraper.py`, `atlassian_scraper.py`) require a working local Chrome/driver setup.
