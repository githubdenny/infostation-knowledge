"""Collect source links for editorial review without publishing summaries."""
from datetime import date
import json
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree


def fetch(url):
    request = Request(url, headers={"User-Agent": "InfoStation-Knowledge/1.0"})
    with urlopen(request, timeout=20) as response:
        return ElementTree.fromstring(response.read(2_000_000))


def nasa():
    for item in fetch("https://www.nasa.gov/feed/").findall("./channel/item")[:20]:
        yield item.findtext("title", ""), item.findtext("link", "")


def medline():
    topics = ("sleep", "exercise", "vision", "hearing", "nutrition", "first aid",
              "oral health", "medical tests", "physical activity", "food safety")
    term = topics[(date.today().toordinal() // 7) % len(topics)]
    query = urlencode({"db": "healthTopics", "term": term, "retmax": 15})
    for entry in fetch(f"https://wsearch.nlm.nih.gov/ws/query?{query}").findall(".//document"):
        yield entry.findtext('./content[@name="title"]', ""), entry.get("url", "")


published = {line.split("\t")[-1] for line in Path("catalog.tsv").read_text().splitlines()}
seen = set(published)
items = []
for provider, hosts, collect in (
    ("NASA", {"www.nasa.gov", "science.nasa.gov"}, nasa),
    ("MedlinePlus", {"medlineplus.gov"}, medline),
):
    try:
        for title, link in collect():
            parts = urlsplit(link)
            if title and parts.scheme == "https" and parts.hostname in hosts and link not in seen:
                seen.add(link)
                items.append({"source": provider, "title": title, "url": link})
    except (OSError, ElementTree.ParseError) as error:
        print(f"{provider}: {error}")
if not items:
    raise SystemExit("No candidate links returned by either source")
Path("candidates.json").write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n")
