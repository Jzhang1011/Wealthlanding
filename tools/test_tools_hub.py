#!/usr/bin/env python3
"""The /tools/ hub lists every tool in the Tools dropdown, generated from site-map.json."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import site_structure as ss  # noqa: E402

cfg = json.loads((ROOT / "components/site-map/site-map.json").read_text(encoding="utf-8"))
hub = (ROOT / "tools/index.html").read_text(encoding="utf-8")

start, end = "<!-- wl:tool-catalog:start -->", "<!-- wl:tool-catalog:end -->"
assert start in hub and end in hub, "tools/index.html is missing the wl:tool-catalog markers"
block = hub.split(start, 1)[1].split(end, 1)[0].strip()
generated = ss.tools_catalog_html(cfg).strip()
assert block == generated, "tools hub catalog is out of date; run python3 tools/build_site_blocks.py"

cards = re.findall(
    r'<a href="([^"]+)" class="tool-card[^"]*"[^>]*>.*?<h3[^>]*>([^<]+)</h3>',
    block,
    re.S,
)
hrefs = [h for h, _ in cards]
labels = {h: label for h, label in cards}

nav_items = ss.tools_nav_items(cfg)
nav_hrefs = [item["href"] for item in nav_items]
assert nav_hrefs, "Tools dropdown is empty"
missing = [h for h in nav_hrefs if h not in hrefs]
assert not missing, f"Tools dropdown items missing from the /tools/ hub: {missing}"

for item in nav_items:
    assert labels[item["href"]] == item["label"], (
        item["href"],
        labels[item["href"]],
        item["label"],
    )

assert "/travel/airlines/status-calculator.html" in hrefs
assert labels["/travel/airlines/status-calculator.html"] == "Is airline status worth the cost?"
assert "/tools/credit-card/" in hrefs
assert labels["/tools/credit-card/"] == "Maximize spending with the right card"
# Retirement scenario lab stays on the hub (as a hub_extra card) even though it
# is no longer in the Tools dropdown Popular column.
assert "/Retirement-simulator/retirement_scenario_lab.html" not in nav_hrefs
assert "/Retirement-simulator/retirement_scenario_lab.html" in hrefs
assert labels["/Retirement-simulator/retirement_scenario_lab.html"] == "Test your retirement plan"
assert "/tools/credit-card/" in nav_hrefs
assert nav_hrefs.count("/tools/credit-card/") == 1

# Hub-only extras remain listed
extra = ss.tools_section(cfg).get("hub_extra", [])
for item in extra:
    assert item["href"] in hrefs, item["href"]
    assert labels[item["href"]] == item["label"], item

for label in labels.values():
    assert "router" not in label.lower(), label

# A Travel filter appears once a travel tool is in the catalog
assert 'data-filter="travel"' in block

print(f"OK: /tools/ hub lists all {len(nav_hrefs)} Tools-menu tools plus {len(extra)} extras")
