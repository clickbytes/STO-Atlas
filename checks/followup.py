"""Mutation controls on an immutable review ledger. No writes or source execution."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1] / 'tools'))
from transfers import atlas, read, packet_rows, signature_changes, load_source

root = atlas.ROOT
packet = read(root / 'campaigns/E.json')
addresses = read(root / 'sources/keys.json')
versions = read(root / 'generated/versions.json')
ledger = read(root / 'reviews/E.json')


def differences(case, sources=versions):
    changes = packet_rows(case, addresses, sources, load_source)
    return signature_changes({row[0]:row[1] for row in changes}, ledger)


def reject(bad):
    try:
        differences(bad)
    except ValueError:
        return
    raise AssertionError('malformed dossier passed')


assert not differences(packet)
clock, force = addresses['D5-04'], addresses['P188']
assert differences(packet, {**versions, clock: 'changed'}) == sorted([clock, force])
assert differences(packet, {**versions, force: 'changed'}) == [force]
assert differences(packet, {**versions, addresses['D7-01']: 'changed'}) == [addresses['D7-01']]
assert differences(packet, dict(reversed(list(versions.items())))) == []
bad = read(root / 'campaigns/E.json')
bad['decisions'][3]['formula'] = 'S+wY'
assert differences(bad) == [clock]
bad['decisions'][3] = bad['decisions'][2]
reject(bad)
reject({**packet,'decisions':packet['decisions'][:-1]})
print('PASS upstream gain, isolated changes, reordered keys, wrong sign, duplicates and missing scope')

# The terrestrial audit is shared by the five decisions. A single edited
# transition without a shared audit change should invalidate only its own row.
from transfers import upstream
packet = read(root / 'campaigns/K.json')
versions = upstream('K')
ledger = read(root / 'reviews/K.json')


def edited(path):
    def fetch(commit, name):
        return load_source(commit, name) + (' revised' if name.endswith('/'+path) else '')
    rows = packet_rows(packet, addresses, versions, fetch)
    return signature_changes({key: value for key, value, *_ in rows}, ledger)


assert edited('TRANSFER.md') == sorted(ledger)
assert edited('D5-03.md') == [addresses['D5-03']]
assert edited('review-cal.md') == sorted([addresses['D5-03'], addresses['D6-01']])
print('PASS K shared decision, isolated optical input and common challenge')
