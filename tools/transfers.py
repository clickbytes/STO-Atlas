"""Trace follow-up claims independently of the frozen translation stages."""
from hashlib import sha256
import json
import subprocess as sp
import sys

import atlas
import catalog


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def read(path):
    return json.loads(path.read_text(), object_pairs_hook=atlas.unique)


def upstream():
    # Some first follow-ups use a historical law without a session 76 dossier.
    historical = {row['id']:digest(row) for row in read(atlas.OUT / 'cards.json')}
    historical.update(read(atlas.OUT / 'versions.json'))
    return historical


def packet_rows(packet, addresses, prior, fetch):
    experiment = 'experiments/' + packet['packet'] + '/'
    reference = packet['evidence']
    common = {f: digest(fetch(reference, experiment + f))
              for f in ('PLAN.md', 'NOTES.md', 'check.py', 'results.txt')}
    seen = set()
    rows = []
    for decision in packet['decisions']:
        alias = decision['alias']
        atlas.require(alias in addresses and alias not in seen, 'invalid or repeated alias ' + alias)
        seen.add(alias)
        key = addresses[alias]
        note = experiment + alias + '.md'
        review = experiment + decision['challenge'] + '.md'
        audit = fetch(reference, review)
        atlas.require(alias in audit, 'challenge lacks target ' + alias)
        body = fetch(reference, note)
        catalog.levels(body)
        for field in ('title', 'reading', 'formula', 'decision', 'next'):
            atlas.require(decision[field].strip() and '\n' not in decision[field], field)
        parents = {k: prior[addresses[k]] for k in decision.get('depends', [])}
        signature = digest([common, decision, prior[key], parents, body, audit])
        rows.append((key, signature, note, review, decision))
    atlas.require(len(rows) == 5, 'five transfers per frozen packet')
    return rows


def signature_changes(actual, reviewed):
    atlas.require(set(actual) == set(reviewed), 'scopes differ')
    return sorted(key for key in actual if reviewed[key] != actual[key])


def build(campaign, prior, fetch):
    packet = read(atlas.ROOT / 'campaigns' / (campaign + '.json'))
    aliases = read(atlas.ROOT / 'sources/keys.json')
    rows = packet_rows(packet, aliases, prior, fetch)
    signatures = {uid: value for uid, value, *_ in rows}
    ledger = read(atlas.ROOT / 'reviews' / (campaign + '.json'))
    stale = signature_changes(signatures, ledger)
    base = atlas.BASE.replace(atlas.META['commit'], packet['evidence'])
    plan = base.replace(packet['evidence'], packet['plan'])
    folder = 'experiments/' + packet['packet'] + '/'
    lines = [
        '# ' + campaign + ' · ' + packet['title'], '',
        f"[Registration](../campaigns/{campaign}.md) · [Frozen protocol]({plan}{folder}PLAN.md) · "
        f"[Lab decision]({base}{folder}NOTES.md) · [Exact replay]({base}{folder}RUN-001.md)", '',
        'Five follow-up dossiers. Every extension awaits its owner. Challenges are internal and scoped. '
        'Historical review stages stay pinned. A recheck suspends the local interpretation.', '',
    ]
    dossiers = read(atlas.OUT / 'versions.json')
    for uid, _, note, review, decision in rows:
        alias = decision['alias']
        primary = uid + '.md' if uid in dossiers else 'index.md'
        state = 'RECHECK' if uid in stale else 'internal challenge recorded'
        lines.extend([
            f"## {alias} · {decision['title']}", '',
            f"[{uid}]({primary}) · [L0–L10]({base}{note}) · [Challenge]({base}{review}) · {state}", '',
            '**Reader** — ' + decision['reading'] + '.', '',
            '**Relation** — $' + decision['formula'] + '$', '',
            decision['decision'], '',
            '**Missing calibration** — ' + decision['next'], '',
        ])
    return '\n'.join(lines), signatures, stale


def load_source(sha, path):
    return atlas.blob(sha, path).decode('utf-8')


if __name__ == '__main__':
    versions = upstream()
    for protocol in sorted((atlas.ROOT / 'campaigns').glob('*.json')):
        label = protocol.stem
        packet = read(protocol)
        sp.run(['git', '-C', atlas.PROJECT, 'merge-base', '--is-ancestor',
                packet['plan'], packet['evidence']], check=True)
        path = 'experiments/' + packet['packet'] + '/PLAN.md'
        atlas.require(load_source(packet['evidence'], path) == load_source(packet['plan'], path),
                      'protocol amended')
        view, _, changed = build(label, versions, load_source)
        dest = atlas.OUT / (label + '.md')
        if '--write' in sys.argv:
            dest.write_text(view)
        atlas.require(view == dest.read_text(), 'stale transfer page ' + label)
        atlas.require(not changed, 'independent recheck required ' + str(changed))
        print('PASS', label, 'five transfers, review inputs and evidence versions')
