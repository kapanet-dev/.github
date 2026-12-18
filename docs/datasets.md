<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Public dataset catalog

From the repository root with Python 3.10+ (standard library only), run
`python scripts/refresh_datasets.py`, review `git diff -- docs/datasets.json`
and submit the catalog change by pull request. Run
`python scripts/refresh_datasets.py --check` for a live read-only comparison
and `python -m unittest discover -s tests -p test_refresh_datasets.py` offline.

In [schema v1](datasets.json), each `github_source` links to the producer
for GitHub to HF publication. [kapa_exam](https://github.com/kapanet-dev/kapa_exam)
owns both exam exports. [kapa_runtime](https://github.com/kapanet-dev/kapa_runtime)
owns the market and R-ONE exports. These mappings are maintained here.
The reverse direction records anonymous HF observations only. Follow
`revision_url` for the exact `observed_revision`. The `sha256` map covers
raw bytes at that commit, with a 2 MiB cap per metadata file.

Only the two exam manifests are verified against each other, byte for byte.
No publisher identity, source commit, bulk file integrity or data accuracy
is certified. Repeated head observations cannot guarantee a remote lock.
If heads move, retry after publication settles. For inventory or metadata
changes, review the public layout and update EXPECTED and tests together.
Never resolve a mixed pair by editing the generated hashes.
