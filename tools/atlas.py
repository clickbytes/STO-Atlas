"""Offline materialization from exact Git blobs. No source expression is executed."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
META = json.loads((ROOT/'sources/manifest.json').read_text())
PROJECT = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT.parents[1]
BASE = 'https://github.com/'+META['eureka']+'/blob/'+META['commit']+'/'
OUT = ROOT/'generated'


def require(test, why):
    if not test:
        raise ValueError(why)


def unique(items):
    result = dict(items)
    require(len(result)==len(items), 'duplicate JSON key')
    return result


def blob(pin, name):
    require(re.fullmatch('[a-f0-9]{40}',pin), 'invalid SHA')
    require(re.fullmatch(r'[A-Za-z0-9_./-]+',name) and '..' not in name, name)
    return subprocess.check_output(['git','-C',str(PROJECT),'show',pin+':'+name])


def read(pin):
    rows = {}
    hashes = {}
    for i in range(1,10):
        source = f'translation/D{i}.json'
        data = blob(pin,source)
        hashes[source] = hashlib.sha256(data).hexdigest()
        doc = json.loads(data,object_pairs_hook=unique)
        for card in doc['cards']:
            key = card['id']
            require(key.startswith(f'D{i}-') and key not in rows, f'duplicate or misplaced {key}')
            rows[key] = card
            for target in [card['note'],*card.get('reviewed',{}).values()]:
                if target not in hashes:
                    hashes[target] = hashlib.sha256(blob(pin,target)).hexdigest()
    return rows,hashes


def build():
    sha = META['commit']
    require(subprocess.check_output(['git','-C',str(PROJECT),'rev-parse',sha+':related/SPECIAL-THEORY-OF-OBJECTIVITY'],text=True).strip()==META['sto'],'pin mismatch')
    rows,digests = read(sha)
    second,again = read(sha)
    require(rows==second and digests==again,'different second intake')
    expected = {}
    for key,title,status,steps,path in csv.reader((ROOT/'sources/annex.tsv').read_text().splitlines(),delimiter='\t'):
        require(key not in expected,key)
        expected[key]=(title,status,steps,path)
    actual={k:(v['title'],v['status'],''.join(sorted(v.get('reviewed',{}))),v['note']) for k,v in rows.items()}
    difference={k:[expected.get(k),actual.get(k)] for k in sorted(expected.keys()|actual.keys()) if expected.get(k)!=actual.get(k)}
    require(not difference,difference)
    statuses=dict(sorted(Counter(c['status'] for c in rows.values()).items()))
    count=[sum(str(i) in c.get('reviewed',{}) for c in rows.values()) for i in range(1,5)]
    silence=sum(bool(c.get('silent_on')) for c in rows.values())
    require(len(rows)==45 and statuses=={'IDENTICAL':4,'REWRITTEN':5,'RESPONDS':23,'SILENT':13},statuses)
    require(count==[45,45,28,0] and silence==42,(count,silence))
    titles=['Mechanics','Gravity','Electromagnetism','Heat','Atomic physics','Particles','Astrophysics','Cosmology','Matter and metrology']
    table=['# Historical source index','',f'[Pinned EUREKA]({BASE}translation) · [Gaps](gaps.md) · [Audit](audit.md) · [All original fields](cards.json)','']
    gaps=['# Historical gaps','','Each gap is a statement about one law. A missing stage means a missing reviewed field.','']
    fields=['# Family map','','The 45 aliases are a closed historical cohort. The proposed 40-field taxonomy has no approved representative denominator.','']
    export=[]
    for i,title in enumerate(titles,1):
        table.extend([f'## D{i} · {title}','','| Card | Status | Reader | Reviewed | Evidence |','|---|---|---|---|---|'])
        fields.append(f'- [D{i} · {title}](index.md#d{i}--{title.lower().replace(" ","-")})')
        for k,c in sorted(rows.items()):
            if not k.startswith(f'D{i}-'):
                continue
            uid=json.loads((ROOT/'sources/keys.json').read_text())[k]
            path=f'translation/D{i}.json'
            export.append({'id':uid,'alias':k,'source':path,'commit':sha,'card':c})
            reviews=' '.join(f'[{stage}]({BASE}{ref})' for stage,ref in sorted(c.get('reviewed',{}).items()))
            table.append(f"| [{k}]({BASE}{path}) · {c['title']} | {c['status']} | {c['reader']} | {reviews} | [Note]({BASE}{c['note']}) |")
            if '3' not in c.get('reviewed',{}):
                gaps.append(f"- **{k}** · {c['title']} · [source]({BASE}{c['note']})")
        table.append('')
    gaps+=['','## Missing-law field by alias','']+[k+' · '+c.get('silent_on','Unknown, key absent')+'\n' for k,c in rows.items()]
    metrics=['# Pinned intake','',sha,'',META['sto'],'',f'{len(rows)} aliases, {sum(count)} reviewed fields, {silence} nonempty silent_on values.',str(statuses),str(count),'Annex row differences after transcription correction: 0.','All note and reviewed paths resolve at the input commit. Unknown keys stay absent. Two extractions agree.','No physical claim is promoted by this check.']
    view={'index.md':table, 'gaps.md':gaps, 'map.md':fields, 'audit.md':metrics}
    files={name:'\n'.join(lines)+'\n' for name,lines in view.items()}
    require(len(export)==len(rows) and {r['alias'] for r in export}==set(rows) and all(r['card']==rows[r['alias']] for r in export),'incomplete source')
    files['cards.json']=json.dumps(export,ensure_ascii=False,indent=2)+'\n'
    files['digests.json']=json.dumps(digests,sort_keys=True,indent=2)+'\n'
    return files


if __name__=='__main__':
    data=build()
    for name,value in data.items():
        p=OUT/name
        if '--write' in sys.argv:
            p.write_text(value,encoding='utf8')
        require(p.is_file() and p.read_text()==value,'stale '+name)
    print(data['audit.md'],end='')
