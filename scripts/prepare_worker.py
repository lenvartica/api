"""Stage only application modules/templates, never virtualenvs or secrets."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'worker_src'
# Do not remove runtime dependency folders or operator files; overwrite managed source only.
DEST.mkdir(exist_ok=True)
for name in ['config','hub']:
    target=DEST/name
    if target.exists(): shutil.rmtree(target)
    for source in (ROOT/name).rglob('*'):
        if not source.is_file() or '__pycache__' in source.parts: continue
        if source.suffix not in ['.py','.html'] or source.name=='tests.py': continue
        relative=source.relative_to(ROOT)
        out=DEST/relative;out.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(source,out)
shutil.copy2(ROOT/'worker.py',DEST/'worker.py')
print('Worker source staged (Python modules and templates only).')
# Fail the build early, with a clear message, if required files are missing from the repo.
_required=['config/settings.py','config/urls.py','config/__init__.py','hub/models.py','hub/views.py','worker.py']
_missing=[r for r in _required if not (DEST/r).is_file()]
if _missing:
    raise SystemExit('BUILD ERROR: missing from the repository: '+', '.join(_missing)+'. Upload the full project, keeping the folder structure (config/settings.py must be inside the config folder).')
