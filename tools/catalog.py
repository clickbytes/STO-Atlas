"""Generate and validate the dossier overlay with a positive, restricted algebra."""
import ast
import csv
from collections import Counter, defaultdict
from graphlib import TopologicalSorter, CycleError
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess as sp
import sys
import atlas

ROOT, OUT, META = atlas.ROOT, atlas.OUT, atlas.META
E1 = META['evidence']
LINK = atlas.BASE.replace(META['commit'],E1)
RATIO = {'v':'VEV','Lambda3':'Lqcd','M':'Planck','Lambda_c':'LambdaCos'}
KINDS = {'requires','reader','response','shared','context','limit','analogy','conditional'}
LABELS = ['identity','conventions','observable','response','ancestry','reconstruction',
          'ablation','extension','prediction','discrimination','confrontation']


def dim(expr, symbols):
    if len(expr)>250:
        raise ValueError('formula too long')
    def term(node):
        if isinstance(node,ast.Name):
            if node.id not in symbols:
                raise ValueError('unknown symbol '+node.id)
            return symbols[node.id][0]
        if isinstance(node,ast.Constant) and type(node.value)==int and node.value>0:
            return 0
        if not isinstance(node,ast.BinOp):
            raise ValueError('restricted syntax')
        a=term(node.left)
        if isinstance(node.op,ast.Pow):
            if not isinstance(node.right,ast.Constant) or type(node.right.value)!=int or not 1<=node.right.value<=8:
                raise ValueError('illegal power')
            return a*node.right.value
        b=term(node.right)
        if isinstance(node.op,ast.Mult):
            return a+b
        if isinstance(node.op,ast.Div):
            return a-b
        if isinstance(node.op,(ast.Add,ast.Sub)) and a==b:
            return a
        raise ValueError('illegal operation or unmatched sum')
    return term(ast.parse(expr,mode='eval').body)


def validate_law(uid, law, aliases, dims):
    atlas.require(uid==aliases[law['alias']], 'wrong identity')
    atlas.require(law['schema_version']==1 and law['primary'] in DOMAINS,'family')
    atlas.require(set(law['auxiliary']).isdisjoint({law['primary']})
                  and set(law['auxiliary'])<=DOMAINS,'auxiliary')
    atlas.require(law['log_domain']=='positive only, zero separately in L3','nonpositive log domain')
    atlas.require(law['symbols']==RATIO,'ambiguous strong scale or cosmological symbol')
    atlas.require(law['relations'],'missing unit fragment')
    for a,b in law['relations']:
        atlas.require(dim(a,dims)==dim(b,dims),'bad dimension in '+law['alias'])


def prove(nodes, edges):
    parents={n:set() for n in nodes}
    for a,b,kind,scope in edges:
        atlas.require(a in nodes and b in nodes and kind in KINDS and scope.strip(), 'orphan or untyped link')
        if kind in {'requires','reader','response','conditional'}:
            parents[b].add(a)
    TopologicalSorter(parents).prepare()
    return parents


def signature(entry,parents,signatures):
    vals=[entry,sorted((p,signatures[p]) for p in parents)]
    return sha256(json.dumps(vals,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def table(name):
    return list(csv.reader((ROOT/'domains'/name).read_text().splitlines(),delimiter='\t'))


def levels(body):
    matches=list(re.finditer(r'(?m)^(\*\*|\[|#+\s*)L(10|[0-9])(?=[ .·])',body))
    atlas.require([int(m[2]) for m in matches]==list(range(11)),body[:65])
    return {f'L{i}':body[m.start():matches[i+1].start() if i<10 else None].strip()
            for i,m in enumerate(matches)}


def rows():
    raw=json.loads((OUT/'cards.json').read_text())
    aliases={r['alias']:r['id'] for r in raw}
    for n,key in enumerate(['C1','C2','C3','C4','C5','P188'],46):
        aliases[key]=f'LAW-{n:06}'
    stable=json.loads((ROOT/'sources/keys.json').read_text(),object_pairs_hook=atlas.unique)
    atlas.require(stable==aliases and len(set(aliases.values()))==51,'address book')
    formulas=json.loads((ROOT/'domains/formulas.json').read_text(),object_pairs_hook=atlas.unique)
    data={}
    for category,alias,field,study,title,claim,depth,test,missing,reader,action in table('core.tsv'):
        uid=aliases[alias]
        path='experiments/R'+study+'/'
        note=path+alias+'.md'
        raw=atlas.blob(E1,note)
        layers=levels(raw.decode())
        entry={'schema_version':1,'id':uid,'alias':alias,'batch':category,'title':title,'primary':field,
               'auxiliary':[],
               'source':note,'sha':E1,'input':sha256(raw).hexdigest(),
               'layers':layers,'response':claim,'derivation':depth,'measurement':test,
               'instrument':reader,'missing':missing,'next':action,'proposal':'pending author',
               'priority':'not assessed','log_domain':'positive only, zero separately in L3',
               'symbols':RATIO,'relations':[[a,b] for name,a,b in formulas['equations'] if name==alias]}
        atlas.require(uid not in data,'duplicate ID')
        validate_law(uid,entry,aliases,formulas['vocabulary'])
        data[uid]=entry
    validate_groups(list(data.values()))
    validate_owners(data,formulas['equations'])
    return data, aliases, formulas


def validate_owners(data,equations):
    keys={row['alias'] for row in data.values()}
    atlas.require(keys=={eq[0] for eq in equations},'unknown or missing equation owner')
    atlas.require(sum(len(row['relations']) for row in data.values())==len(equations),'unconsumed equation')



def validate_groups(cards):
    expected={'A':'D7-01 D7-02 D7-03 D7-04 D7-05','B':'D6-01 D5-01 D5-02 D9-01 D9-02',
              'C':'C1 C2 C3 C4 C5','D':'D6-04 D5-04 D2-05 D1-03 P188'}
    atlas.require(len(cards)==20 and len({c['id'] for c in cards})==20 and
                  len({c['alias'] for c in cards})==20,'duplicate dossier')
    for key,names in expected.items():
        subset=[c['alias'] for c in cards if c['batch']==key]
        atlas.require(set(subset)==set(names.split()),'batch scope '+key)



domains=table('families.tsv')
DOMAINS={r[0] for r in domains}
REVIEW={'A':('review-A','review-B'),'B':('review-A','review-B'),'C':('review',),'D':('review-A','review-B')}


def views():
    records,aliases,formulas=rows()
    atlas.require(len(records)==20 and len(DOMAINS)==40 and sum(int(d[2]) for d in domains)==1435,'size')
    edges=table('edges.tsv')
    aliasrow={v['alias']:v for v in records.values()}
    parents=prove(aliasrow,edges)
    sourcehash={}
    for key in TopologicalSorter(parents).static_order():
        row=aliasrow[key]
        path=row['source'].rsplit('/',1)[0]+'/'
        related={f:sha256(atlas.blob(E1,path+f)).hexdigest() for f in ['PLAN.md','NOTES.md','check.py','results.txt']}
        parent_links=[edge for edge in edges if edge[1]==key and edge[2] in {'requires','response','reader','conditional'}]
        scope={k:v for k,v in row.items() if k not in ('sha','input','layers')}
        scope['body']=' '.join(' '.join(t.split()) for t in row['layers'].values())
        scope['definitions']={name:formulas['vocabulary'][name] for name in {tok for pair in row['relations'] for side in pair for tok in re.findall('[A-Za-z][A-Za-z0-9_]*',side)}}
        for adjunct in REVIEW[row['batch']]:
            related[adjunct]=sha256(atlas.blob(E1,path+adjunct+'.md')).hexdigest()
        if row['batch']=='A':
            related['terminal']=sha256(atlas.blob(E1,path+'review-final.md')).hexdigest()
        if key.startswith('D'):
            rel='translation/'+key.split('-')[0]+'.json'
            legacy=next(c for c in json.loads(atlas.blob(E1,rel))['cards'] if c['id']==key)
            related['legacy']=legacy
            related['trace']={loc:sha256(atlas.blob(E1,loc)).hexdigest() for loc in
                              [legacy['note'],*legacy.get('reviewed',{}).values()]}
        if key=='P188':
            related['paper']=sha256(atlas.blob(E1,'papers/P188/registry.json')).hexdigest()
        sourcehash[key]=signature([scope,sorted(parent_links),related,META['sto']],parents[key],sourcehash)
    ledger=json.loads((ROOT/'reviews/snapshot.json').read_text()) if (ROOT/'reviews/snapshot.json').is_file() else {}
    imports={row['alias']:row['card'] for row in json.loads((OUT/'cards.json').read_text())}
    atlas.require(not ledger or ledger.keys()==records.keys(),'unmatched scope keys')
    outputs={}
    pending=['# Decision board','','All listed transfers require author adjudication. There is no approved extension.','']
    index=['# Four joined campaigns','',f'[Pinned E1]({LINK}experiments) · [Graph](network.md) · [Owner decisions](decisions.md) · [Historical gaps](gaps.md) · [D7](A.md)','']
    impact=['# Change one premise','','Proof, response and conditional edges propagate dependency staleness. A shared fit calls for a covariance audit. Analogy and context require a separate ruling.','']
    graph=['# Directed input transfers','','~~~mermaid','flowchart LR']
    for src,dst,kind,note in edges:
        graph.append(f'  {aliases[src]}["{src}"] -->|{kind}| {aliases[dst]}["{dst}"]')
    graph+=['~~~','','| From | To | Type | Domain gate |','|---|---|---|---|']
    for a,b,c,d in edges:
        graph.append(f'| [{a}]({aliases[a]}.md) | [{b}]({aliases[b]}.md) | {c} | {d} |')
    for family,name,_,example in domains:
        atlas.require(example=='-' or example in aliases,'domain anchor')
    costs=defaultdict(list)
    for code,(n,category) in enumerate(zip(range(588,592),'ABCD')):
        base=f'experiments/R{n}/'
        protocol=f'[Protocol]({LINK}{base}PLAN.md)'
        page=[f'# {category} · R{n}','','[All campaigns](campaigns.md) · '+protocol+f' · [Synthesis]({LINK}{base}NOTES.md)','']
        for key,row in aliasrow.items():
            if row['batch']!=category:
                continue
            uid=row['id']
            age='linked AI audit, pending science' if ledger.get(uid)==sourcehash[key] else ('recheck' if uid in ledger else 'pending')
            path=row['source']
            check=atlas.blob(E1,path)
            atlas.require(row['input']==sha256(check).hexdigest(),key)
            reviewed=REVIEW[category]
            if category=='A':
                reviewed=[reviewed[int(key[-1])>3]]
            if category=='B':
                reviewed=[reviewed[key.startswith('D9')]]
            if category=='D':
                reviewed=[reviewed[key not in ('D1-03','D6-04')]]
            if category=='A': reviewed=list(reviewed)+['review-final']
            challenges=[]
            for tag in reviewed:
                note=base+tag+'.md'
                atlas.require(atlas.blob(E1,note),note)
                challenges.append(f'[Internal audit]({LINK}{note})')
            source=f'[Reader and premises]({LINK}{path})'
            page.append(f"- [{key} · {row['title']}]({uid}.md) · {row['measurement']} · {age}")
            pending.append(f"- [ATX-{key}]({uid}.md) · {row['next']} Cost to test · {row['missing']} [Scope]({LINK}{path})")
            costs[row['primary']].append(f'[{key}]({uid}.md)')
            original=imports.get(key)
            legacy=(f"Historical {original['status']}. [All fields](cards.json) · [Original note]({atlas.BASE}{original['note']})" if original else 'New material reader family' if category=='C' else 'Method, excluded from law counts')
            card=[f"# {key} · {row['title']}",'',uid+' · '+row['primary']+' · '+legacy,'',source+' · '+protocol+' · '+' · '.join(challenges), '',
                  '| Layer | Decision |','|---|---|',f"| Physical transfer | {row['response']} |",f"| Scope | {row['derivation']} |",f"| Acquisition | {row['instrument']} |",f"| Comparison | {row['measurement']} |",f"| Removal | {row['missing']} |",f"| Author | {row['proposal']} |",f"| Link challenge | {age} at E1, analytical scope only |",'']
            if original:
                card+=['## Historical form','','$$'+original['formula']+'$$','','Held · '+original['held'],'','Missing · '+original.get('silent_on','unknown'),'']
            card+=['## Scientific trace','','The underlying prose below is a deterministic E1 exposure. Scientific edits belong at the evidence path.','']
            for field,paragraph in row['layers'].items():
                card.append(paragraph+'\\n')
            def repair(match):
                url=match.group(1)
                if url=='cards.json':return match[0]
                if url.startswith(('https://','#','http://')):
                    return match[0]
                from posixpath import normpath
                target=normpath(base+url)
                if target.startswith('related/SPECIAL-THEORY-OF-OBJECTIVITY/'):
                    return '](https://github.com/'+META['eureka'].split('/')[0]+'/SPECIAL-THEORY-OF-OBJECTIVITY/blob/'+META['sto']+'/'+target.split('/',2)[2]+')'
                atlas.require(not target.startswith('../'),'path escape')
                atlas.blob(E1,target.split('#')[0])
                return ']('+LINK+target+')'
            outputs[uid+'.md']=re.sub(r'\]\(([^ )]+)\)',repair,'\n'.join(card))
        outputs[category+'.md']='\n'.join(page)+'\n'
        index+=['',f'## [Campaign {category}]({category}.md)','']+page[4:]
    impact+=['| Changed parent | Reopen dependent claims | Other neighbours to inspect |','|---|---|---|']
    for key in aliasrow:
        touched={key}
        for v in TopologicalSorter(parents).static_order():
            if touched & parents[v]:
                touched.add(v)
        def links(keys):
            return ', '.join(f'[{a}]({aliases[a]}.md)' for a in sorted(keys)) or 'None'
        others={b for a,b,_,_ in edges if a in touched} - touched
        impact.append(f'| {links([key])} | {links(touched-{key})} | {links(others)} |')
    impact+=['','A component with a genuinely separate evidence path can survive. Dropping the propagation coefficient reopens the stellar transfer, the isotope scale response and its material assumptions. The positive mass inputs in the Sirius orbit and the equilibrium-free orbital pulsar inversion remain usable. A change to the B echo geometry leaves the C4 thermal comparison available.']
    overview=['# Where the families are','', '[Scope correction](../corrections/COUNT.md). All denominators await owner review. Every budget is provisional. The last column is a navigation example.','',
              '| Family | Domain | Planned | Example | Current local questions |','|---|---|---|---|---|']
    for field,name,cost,example in domains:
        overview.append(f'| {field} | {name} | {cost} | {example} | '+', '.join(costs[field])+' |')
    queue=['# Current decision boundary','','View the historical [17 open measurement fields](gaps.md), [premise consequences](impact.md) and [20 decisions](campaigns.md).','']
    for kind in sorted(set(r['measurement'] for r in records.values())):
        queue+=['- '+kind+' · '+', '.join('['+r['alias']+']('+r['id']+'.md)' for r in records.values() if r['measurement']==kind)]
    queue+=['','No authority to approve extensions or change author premises. Every proposal below pays an extra input.','']+pending[2:]
    for name,lines in [('network',graph),('campaigns',index),('impact',impact),('fields',overview),('decisions',queue)]:
        outputs[name+'.md']='\n'.join(lines)+'\n'
    outputs['layers.json']=json.dumps(records,indent=2,ensure_ascii=False)+'\n'
    outputs['versions.json']=json.dumps({aliases[k]:v for k,v in sorted(sourcehash.items())},indent=2)+'\n'
    return outputs


def checks():
    data,aliases,spec=rows()
    dims=spec['vocabulary']
    def denied(name,fn):
        try:
            fn()
        except (ValueError,SyntaxError,CycleError):
            print('REJECT',name)
            return
        raise AssertionError(name)
    denied('dangling parent',lambda:prove({'a'},[('b','a','requires','x')]))
    denied('bad physical dimension',lambda:validate_law(aliases['C4'],dict(data[aliases['C4']],relations=[['K','W']]),aliases,dims))
    denied('cycle', lambda:prove({'a','b'},[('a','b','response','u'),('b','a','requires','v')]))
    denied('mixed units',lambda:dim('D+W',dims))
    denied('formula call',lambda:dim('__import__("sys")',dims))
    denied('QCD vs cosmic',lambda:validate_law(aliases['C4'],dict(data[aliases['C4']],symbols={**RATIO,'Lambda3':'LambdaCos'}),aliases,dims))
    denied('unregistered log branch',lambda:validate_law(aliases['C4'],dict(data[aliases['C4']],log_domain='everywhere'),aliases,dims))
    denied('duplicated keys',lambda:json.loads('{"id":1,"id":2}',object_pairs_hook=atlas.unique))
    denied('alias collision',lambda:validate_groups(list(data.values())[:-1]+[next(iter(data.values()))]))
    denied('batch mismatch',lambda:validate_groups([dict(v,batch='R') for v in data.values()]))
    denied('missing equation',lambda:validate_law(aliases['C4'],dict(data[aliases['C4']],relations=[]),aliases,dims))
    assert signature(['requires','same slope'],[],{})!=signature(['conditional','different slope'],[],{})
    denied('orphan dimension fragment',lambda:validate_owners(data,spec['equations']+[['C999','K','K']]))
    key='C4'
    parents=prove({'C1','C4','C5'},[('C1','C4','requires','mass'),('C4','C5','requires','mode')])
    draft={k:{'input':'stable'} for k in parents}
    def trace():
        result={}
        for name in TopologicalSorter(parents).static_order():
            result[name]=signature(draft[name],parents[name],result)
        return result
    a=trace()
    assert a==trace()
    draft['C1']['input']='source added'
    b=trace()
    assert {k for k in parents if a[k]!=b[k]}==set(parents)
    print('PASS transitive freshness, reordered serialization, historical retention')
    print('PASS',len(data),'targets, 11 levels,',len(spec['equations']),'typed equations, 40 provisional fields, 1435 budget')


if __name__=='__main__':
    files=views()
    for name,body in files.items():
        p=OUT/name
        if '--write' in sys.argv:
            p.write_text(body)
        atlas.require(p.exists() and p.read_text()==body,'stale '+name)
    checks()
