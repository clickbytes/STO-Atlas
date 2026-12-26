"""Physical reader and overlay mutation controls with no formula execution."""
from copy import deepcopy
from fractions import Fraction as Q
import json
from pathlib import Path
import math
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import catalog as g


def match(record):
    a=record['isotope']
    u=Q(1,10)
    g.atlas.require(a['orientation']=='D/H' and set(a['held'])=={'point Coulomb','common nuclear response','same electronic reader'},'isotope gates')
    g.atlas.require((1+u)/(1+u/2)==Q(*a['ratio']),'isotope ratio')
    g.atlas.require(u/(1+u)-u/(2+u)==Q(*a['slope']),'log sensitivity')
    b=record['mass']
    f=4*math.pi**2*3.97755607**3/(1.3271244e20/299792458**3*(4.76694461936*86400)**2)
    g.atlas.require(b['function'][0]<=f<=b['function'][1],'gravitational parameter units')
    m=math.sqrt((.253*.99908)**3/f)-.253
    g.atlas.require(b['central'][0]<=m<=b['central'][1] and b['mode']=='rotating member','wrong target')
    joint=record['link']
    for k in ['reference','epochs','region','support','held','rival','limit']:
        g.atlas.require(joint[k],k)
    g.atlas.require(joint['epochs']=='matched proper epochs','incompatible epochs')
    g.atlas.require(joint['species']=='proton','sensitivity mismatch')
    g.atlas.require(joint['support']=='matched linear transfer','different kernels')
    g.atlas.require(set(joint['held'])=={'known alpha','fixed composition','independent orbit','fixed structure','calibrated fp'},'missing hold')
    print('PASS physical challenge',float(f),float(m))


def reject(f):
    try:
        f()
    except ValueError as exc:
        print('REJECT',exc)
        return
    raise AssertionError('mutant survived')


obj=json.loads((g.ROOT/'domains/contracts.json').read_text())
match(obj)
for key,field,change in [
    ('isotope','slope',[-10,231]),
    ('isotope','ratio',[11,21]),
    ('isotope','orientation','H/D'),
    ('mass','mode','maximum cold mass'),
    ('mass','function',[2.97,2.98]),
    ('link','held',['known alpha']),
    ('link','epochs','unrelated star and lab'),
    ('link','support','centroids only'),
    ('link','species','neutron share')]:
    bad=deepcopy(obj)
    bad[key][field]=change
    reject(lambda:match(bad))
for file in g.OUT.glob('*.md'):
    for value in re.findall(r'\]\(([^ )]+)\)',file.read_text()):
        if value.startswith(('https:','http:','#')):
            continue
        dest=(file.parent/value.split('#')[0]).resolve()
        g.atlas.require(dest.is_relative_to(g.ROOT) and dest.is_file(),str(dest))
print('PASS local Markdown destinations in all generated views')
