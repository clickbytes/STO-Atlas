"""Read-only comparison against an explicit EUREKA commit at the same project."""
from pathlib import Path
import json
from hashlib import sha256
import re
import subprocess as sp
import sys
import atlas

source=atlas.META['commit']
target=sys.argv[2] if len(sys.argv)>2 else atlas.META['evidence']
atlas.require(re.fullmatch('[a-f0-9]{40}',target),'full target revision required')
a,ha=atlas.read(source)
b,hb=atlas.read(target)
print('# What changed relative to Annex A?')
print(f"\nInput {source}\n\nComparison {target}")
changes=0
for alias in sorted(set(a)|set(b)):
    if alias not in a or alias not in b:
        print('-',alias,'added' if alias in b else 'absent')
        changes+=1
        continue
    left,right=a[alias],b[alias]
    fields=[key for key in sorted(set(left)|set(right)) if
            key not in left or key not in right or left[key]!=right[key]]
    trace=[v for v in [left['note'],*left.get('reviewed',{}).values()] if ha[v]!=hb.get(v)]
    if fields or trace:
        changes+=1
        print('-',alias,'reassess fields',fields,'or source paths',trace)
print('\nChanged aliases including linked evidence',changes)
print('\nRaw D files changed',sorted(key for key in ha if key.startswith('translation/') and ha[key]!=hb.get(key)))
print('\nNew study dossiers are overlays. Retain the old reviews at their old pin.')
