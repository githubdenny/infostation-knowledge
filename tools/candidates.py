"""Produce a source-link queue for editorial review."""
import json
import urllib.request
from pathlib import Path
from xml.etree import ElementTree

feeds = {"NASA": "https://www.nasa.gov/feed/",
         "MedlinePlus": "https://medlineplus.gov/xml.html"}
catalog = Path("catalog.tsv").read_text()
items = []
for provider, url in feeds.items():
    if provider == "MedlinePlus":
        items.append({"source": provider, "title": "健康主题资料清单", "url": url})
        continue
    try:
        with urllib.request.urlopen(url, timeout=20) as response:
            root = ElementTree.fromstring(response.read(2_000_000))
    except (OSError, ElementTree.ParseError) as error:
        print(f"{provider}: {error}")
        continue
    for item in root.findall("./channel/item")[:20]:
        link = item.findtext("link", "")
        title = item.findtext("title", "")
        if title and link.startswith("https://www.nasa.gov/") and link not in catalog:
            items.append({"source": provider, "title": title, "url": link})
Path("candidates.json").write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n")
