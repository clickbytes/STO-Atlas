# Acceptance and recovery

The full replay below uses a clean Atlas clone and local Git objects in EUREKA. The historical source files, notes and reviews are read with git show at fixed pins. No external checkout is changed. Python standard library is sufficient.

~~~sh
python3 -B tools/atlas.py /path/to/EUREKA
python3 -B tools/delta.py /path/to/EUREKA
python3 -B tools/catalog.py /path/to/EUREKA
python3 -B checks/hostile.py /path/to/EUREKA
python3 -B checks/replay.py /path/to/EUREKA
~~~

For an authorized rebuild append --write after the EUREKA path in the first and third commands. Redirect the second to generated/delta.md. Inspect the worktree and compare with the challenged inputs. On a stale review, the build prints a recheck decision on dependents. The acceptance replay requires a new recorded decision on every modified reviewed scope. Without this, the old snapshot remains archived and verification fails closed.

[Historical dispositions](../generated/audit.md) · [Graph challenges](overlay.txt) · [Physical controls](hostile.txt). The equality tests use one exact rational isotope example and one positive timing inversion with explicit precision. They refute a sign, scale, unit and target substitution on those examples only. Re-evaluating the timing mass from rounded inputs cannot recover its joint posterior. Full claims are linked to the parent laboratory at the evidence pin. The alias cohort is fixed. Running the exporter twice cannot establish independence in a scientific argument.

Code in this release parses a small dimension fragment. TeX and imported coefficient strings are displayed as data. The parent tool for the source cohort is allowed only on trusted, pinned inputs. A trusted source checkout and a local analysis repository are assumed. No package installation, external script or simulation is part of the overlay replay.
