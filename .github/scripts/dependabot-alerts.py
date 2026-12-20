"""Dependabot gate of the CI: fails while the repository has an open alert of moderate severity or more.

The job token cannot read these alerts: a fine-grained token (Dependabot alerts: read) is given in the
DEPENDABOT_ALERTS_TOKEN secret. Without it, a warning only. Low alerts are only reported.
"""

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

LEVELS = {"low": 1, "medium": 2, "high": 3, "critical": 4}
WARN_DAYS = 14
REPO = os.environ["GITHUB_REPOSITORY"]
PROCEDURE = f"""Procedure de creation du jeton :
  1. https://github.com/settings/personal-access-tokens/new (Fine-grained token)
     - Token name : {REPO.split('/')[-1]} Dependabot CI
     - Expiration : 366 jours
     - Repository access : Only select repositories > {REPO}
     - Permissions > Repositories : Dependabot alerts = Read-only
  2. Generate token, puis copier le jeton (il n'est affiche qu'une fois).
  3. https://github.com/{REPO}/settings/secrets/actions : creer ou modifier DEPENDABOT_ALERTS_TOKEN.
  4. Relancer la CI."""


def expiry_warning(header):
    for pattern in ("%Y-%m-%d %H:%M:%S UTC", "%Y-%m-%d %H:%M:%S %z"):
        try:
            expires = datetime.strptime(header, pattern).replace(tzinfo=timezone.utc)
            break
        except ValueError:
            continue
    else:
        return
    days = (expires - datetime.now(timezone.utc)).days
    print(f"Jeton DEPENDABOT_ALERTS_TOKEN valable jusqu'au {expires:%d/%m/%Y} ({days} jour(s)).")
    if days <= WARN_DAYS:
        print(f"::warning::Le jeton DEPENDABOT_ALERTS_TOKEN expire dans {days} jour(s) : le remplacer.")
        print(PROCEDURE)


token = os.environ.get("DEPENDABOT_TOKEN", "")
if not token:
    print("::warning::Secret DEPENDABOT_ALERTS_TOKEN absent : alertes Dependabot non verifiees.")
    print(PROCEDURE)
    sys.exit(0)

url = f"https://api.github.com/repos/{REPO}/dependabot/alerts?state=open&per_page=100"
alerts, checked_expiry = [], False
while url:
    request = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": "Bearer " + token,
    })
    try:
        with urllib.request.urlopen(request) as response:
            if not checked_expiry:
                expiry_warning(response.headers.get("github-authentication-token-expiration", ""))
                checked_expiry = True
            alerts += json.load(response)
            links = response.headers.get("Link", "")
            url = next((part.split(";")[0].strip(" <>") for part in links.split(",") if 'rel="next"' in part), None)
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", "replace")[:300]
        if error.code == 401:
            print("::error::Jeton DEPENDABOT_ALERTS_TOKEN expire ou revoque : le recreer.")
        else:
            print(f"::error::API Dependabot inaccessible ({error.code}) : {body}")
        print(PROCEDURE)
        sys.exit(1)

blocking = 0
for alert in sorted(alerts, key=lambda a: -LEVELS.get(a["security_advisory"]["severity"], 0)):
    advisory, package = alert["security_advisory"], alert["dependency"]["package"]
    patched = (alert.get("security_vulnerability") or {}).get("first_patched_version") or {}
    severity = advisory["severity"]
    is_blocking = LEVELS.get(severity, 0) >= LEVELS["medium"]
    blocking += is_blocking
    print(f"{'A corriger' if is_blocking else 'Signalee'} : #{alert['number']} {severity} "
          f"{package['ecosystem']}:{package['name']} ({alert['dependency'].get('manifest_path')}) "
          f"corrige en {patched.get('identifier') or 'aucune version'} - {advisory['summary']} {alert['html_url']}")
print(f"{len(alerts)} alerte(s) Dependabot ouverte(s), dont {blocking} a corriger.")
sys.exit(1 if blocking else 0)
