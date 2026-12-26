# Reproduce the published catalogue

The owner requested publication on 26 December 2026. The original standalone history is preserved at 88c0eda in [STO-Atlas](https://github.com/clickbytes/STO-Atlas). The [lab](https://github.com/clickbytes/EUREKA) pins the catalogue. Both EUREKA revisions in [the manifest](manifest.json) are earlier inputs. No submodule points upstream from here.

From a new empty directory, with full Git history available:

~~~sh
git clone --no-recurse-submodules https://github.com/clickbytes/EUREKA.git EUREKA
cd EUREKA
git submodule update --init -- related/STO-Atlas
python3 -B related/STO-Atlas/checks/replay.py .
~~~

On an earlier EUREKA commit without this gitlink use git clone https://github.com/clickbytes/STO-Atlas.git related/STO-Atlas in a vacant path and select the intended Atlas commit. An archived zip of EUREKA alone lacks the required historical objects. Fetch full EUREKA history before comparison. A standalone clone can pass an explicit checkout path to checks/replay.py. Its catalogue checks need no STO checkout.

## Review and rollback

Freeze EUREKA evidence first, then an Atlas version, then the parent pointer. Inspect git diff --submodule=log and git ls-tree HEAD related/STO-Atlas. Compare git -C related/STO-Atlas rev-parse HEAD to the recorded pointer. Check for local edits before changing a checkout. For recovery in an isolated worktree use git restore --source=PREVIOUS_PARENT --staged -- related/STO-Atlas followed by git submodule update --checkout -- related/STO-Atlas. Replay before a new parent commit. Never force a dirty checkout.

Use python3 -B tools/delta.py /path/to/EUREKA FULL_EUREKA_SHA within Atlas before adopting a new baseline. Retain the prior edition and reviewed scopes. Source terms remain as recorded in the manifest. Publication carries no decision on the proposed extensions.
