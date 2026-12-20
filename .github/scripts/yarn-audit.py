"""yarn audit gate of the CI, build tools included.

Reads `yarn audit --json` (one JSON object per line) on stdin and fails on any advisory of moderate
severity or more. Advisories without a patched release go in IGNORED with the reason.
"""

import json
import sys

LEVELS = {"info": 0, "low": 1, "moderate": 2, "high": 3, "critical": 4}

# Advisory id: why it cannot be fixed yet. Remove the line as soon as a patched release exists.
IGNORED = {}

found, ignored = {}, {}
for raw in sys.stdin:
    raw = raw.strip()
    if not raw:
        continue
    event = json.loads(raw)
    if event.get("type") != "auditAdvisory":
        continue
    advisory = event["data"]["advisory"]
    if LEVELS.get(advisory.get("severity"), 0) < LEVELS["moderate"]:
        continue
    ghsa = advisory.get("github_advisory_id") or str(advisory.get("id"))
    line = (f"{advisory.get('severity')} {advisory.get('module_name')} {advisory.get('vulnerable_versions')}"
            f" -> {advisory.get('patched_versions')} {ghsa} {advisory.get('title', '')}")
    (ignored if ghsa in IGNORED else found)[ghsa] = line

for ghsa, line in sorted(ignored.items()):
    print(f"Ignoree ({IGNORED[ghsa]}) : {line}")
for line in sorted(found.values()):
    print(f"A corriger : {line}")
print(f"{len(found)} faille(s) a corriger, {len(ignored)} ignoree(s) sans correctif publie.")
sys.exit(1 if found else 0)
