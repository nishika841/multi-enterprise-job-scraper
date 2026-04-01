import sys
import requests

url = sys.argv[1]
out = sys.argv[2]
text = requests.get(url, timeout=40).text
with open(out, "w", encoding="utf-8") as f:
    f.write(text)
print("saved", out, "len", len(text))
