"""Validate the append-only catalogue and render small static device packets."""
import argparse
import csv
import html
import json
import subprocess
from pathlib import Path
from urllib.parse import urlsplit

BASE = Path(__file__).resolve().parents[1]
CATALOG = BASE / "catalog.tsv"

def read_catalog(lines):
    topics = set()
    titles = set()
    entries = []
    for topic, title, summary, detail, source, url in csv.reader(lines, delimiter="\t"):
        assert topic and topic not in topics, topic
        assert title and title not in titles and len(title.encode()) < 52, title
        assert summary and detail and source
        assert len((summary + "\n" + detail + "\n出处  " + source).encode()) < 424, title
        assert all(len(value) <= limit for value, limit in zip(
            (title, summary, detail, source), (18, 58, 76, 24))), title
        assert urlsplit(url).scheme == "https" and urlsplit(url).hostname, url
        topics.add(topic)
        titles.add(title)
        entries.append({"id": len(entries) + 1, "title": title, "summary": summary,
                        "detail": detail, "source": source, "url": url})
    return entries

entries = read_catalog(CATALOG.read_text().splitlines())
assert entries, "catalogue is empty"
# Published IDs are line positions. Keep the published prefix byte-for-byte.
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--base", default="HEAD")
base = parser.parse_args().base
previous = subprocess.run(["git", "show", f"{base}:catalog.tsv"], cwd=BASE,
                          capture_output=True, text=True)
if previous.returncode == 0:
    assert entries[:len(read_catalog(previous.stdout.splitlines()))] == read_catalog(previous.stdout.splitlines()), "append new entries at the end"

pack_dir = BASE / "docs" / "packs"
pack_dir.mkdir(parents=True, exist_ok=True)
for start in range(0, len(entries), 8):
    packet = {"v": 1, "entries": [
        {key: value for key, value in entry.items() if key != "url"}
        for entry in entries[start:start + 8]]}
    data = json.dumps(packet, ensure_ascii=False, separators=(",", ":")) + "\n"
    assert len(data.encode()) <= 4096
    (pack_dir / f"{start // 8}.json").write_text(data)
lines = ['<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">',
         '<title>今日一条 · InfoStation</title><h1>今日一条</h1><ol>']
for entry in entries:
    lines.append(f'<li><a href="{html.escape(entry["url"], quote=True)}">{html.escape(entry["title"])}</a> · {html.escape(entry["source"])}</li>')
(BASE / "docs" / "index.html").write_text("\n".join(lines + ["</ol>"]) + "\n")
(BASE / "docs" / ".nojekyll").touch()
