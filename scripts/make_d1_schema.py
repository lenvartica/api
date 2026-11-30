"""Generate schema.sql for Cloudflare D1 from Django migrations (run locally).

  pip install -r requirements-local.txt
  python scripts/make_d1_schema.py
  npx wrangler d1 execute decan-hub --remote --file=schema.sql

Then optionally load the catalog:  python manage.py seed_catalog  (needs a working D1 connection).
"""
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def run(*args):
    return subprocess.run([sys.executable, 'manage.py', *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout

plan = [m for m in re.findall(r'\[.\]\s+(\S+)\.(\S+)', run('showmigrations', '--plan'))]
out = []
for app, name in plan:
    sql = run('sqlmigrate', app, name)
    lines = [l for l in sql.splitlines() if not re.match(r'\s*(BEGIN|COMMIT)\b', l, re.I)]
    out.append(f'-- {app}.{name}\n' + '\n'.join(lines))
(ROOT / 'schema.sql').write_text('\n\n'.join(out) + '\n')
print(f'Wrote schema.sql with {len(plan)} migrations')
