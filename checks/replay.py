"""One offline entry point. Regenerate twice in memory and compare every view."""
import subprocess as sp
import sys
from pathlib import Path
import re
import json

root=Path(__file__).resolve().parents[1]
src=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root.parents[1]
sys.path.insert(0,str(root/'tools'))
import atlas
import catalog
py=sys.executable
for script in ('tools/transfers.py','checks/followup.py','tools/atlas.py','tools/catalog.py','checks/hostile.py','tools/delta.py'):
    result=sp.check_output([py,'-B',script,str(src)],text=True,cwd=root)
    print(result.strip())
    if script=='tools/delta.py':
        assert result==(root/'generated/delta.md').read_text()
raw=json.loads((root/'generated/cards.json').read_text())
assert len(raw)==45 and len({c['id'] for c in raw})==45
assert atlas.build()==atlas.build()
assert catalog.views()==catalog.views()
nodes={r['alias']:r['id'] for r in raw}
assert len(nodes)==45
assert set(nodes)=={f'D{i}-{j:02}' for i in range(1,10) for j in range(1,6)}
assert all(key in c['card'] for c in raw for key in ('title','note','reader','status','held','responses','objective'))
snapshot=json.loads((root/'reviews/snapshot.json').read_text())
latest=json.loads((root/'generated/versions.json').read_text())
assert snapshot==latest, 'current packet has an unreviewed amendment. Retain the old snapshot, ask for a new independent challenge and inspect the recheck badges.'
for i in range(588,592):
    for path in ('PLAN.md','NOTES.md','check.py','results.txt','RUN-001.md'):
        assert atlas.blob(atlas.META['evidence'],f'experiments/R{i}/'+path)
for f in root.rglob('*.md'):
    if '.git' in f.parts:
        continue
    for url in re.findall(r'\]\(([^ )]+)\)',f.read_text()):
        if url.startswith(('https://','http://','#')):
            continue
        path=(f.parent/url.partition('#')[0]).resolve()
        atlas.require(path.is_relative_to(root) and path.is_file(),str(path))
print('PASS view equality, closed aliases, source traces, dossier dependency freshness and local Markdown links')
