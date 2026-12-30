"""Refreshes the "Latest pushes" list in README.md from public repos. Uses the gh CLI."""
import json, os, re, subprocess
from datetime import datetime

USER, SHOW = "Kushalsathe123", 4
SKIP = {USER, "neetcode-submissions", "Kushal_Notes", "Kushal_Portfolio", "alcovia-onboarding-engine"}

out = subprocess.run(["gh", "api", f"users/{USER}/repos?sort=pushed&per_page=50&type=owner"],
                     capture_output=True, encoding="utf-8", check=True, timeout=60).stdout
rows = []
for r in json.loads(out):
    if r["fork"] or r["archived"] or r["private"] or r["name"] in SKIP:
        continue
    when = datetime.strptime(r["pushed_at"], "%Y-%m-%dT%H:%M:%SZ").strftime("%b %Y")
    parts = [f'[{r["name"]}]({r["html_url"]})', r["language"], when]
    rows.append("- " + ", ".join(p for p in parts if p))
rows = rows[:SHOW]
if not rows:
    raise SystemExit("No repos returned; README left unchanged.")

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "README.md")
with open(path, encoding="utf-8") as f:
    old = f.read()
new, n = re.subn(r"(<!-- latest:start -->\n).*?(<!-- latest:end -->)",
                 lambda m: m[1] + "\n".join(rows) + "\n" + m[2], old, flags=re.S)
if n != 1:
    raise SystemExit("Markers not found in README.md")
with open(path, "w", encoding="utf-8", newline="\n") as f:
    f.write(new)
