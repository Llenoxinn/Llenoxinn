#!/usr/bin/env python3
"""Profile views from komarev.com, shown on the tally counter under the contact intercoms.

The README carries komarev's invisible hit pixel; GitHub's image proxy loads it on every
profile view and komarev counts that load. Reading the number from here adds no view,
because komarev counts only requests from the github-camo proxy. Saves the reading to
lab/data/views.json, redraws assets/visitors/counter-*.svg and refills the VISITORS block.
If komarev is unreachable, the last reading stays up.

    python lab/views.py
"""
import json
import re
import urllib.request

import console
from notebook import ROOT

DATA = ROOT / "lab" / "data" / "views.json"


def fetch():
    req = urllib.request.Request(console.COUNTER, headers={"User-Agent": "dexterslab-lab"})
    with urllib.request.urlopen(req, timeout=30) as r:
        svg = r.read().decode("utf-8")
    counts = re.findall(r">([\d,]+)</text>", svg)
    if not counts:
        raise RuntimeError("no count in the badge")
    return int(counts[-1].replace(",", ""))


def main():
    try:
        views = fetch()
    except Exception as e:  # noqa: BLE001 - keep the last reading rather than fail the rounds
        print(f"::warning::komarev.com unavailable, keeping the last reading ({e})")
        return
    d = json.loads(DATA.read_text(encoding="utf-8"))
    d["views"] = views
    DATA.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
    changed = console.write_views()
    print(f"views: {views}, README {'updated' if changed else 'unchanged'}")


if __name__ == "__main__":
    main()
