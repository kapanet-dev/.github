<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Public dataset catalog

From the repository root with Python 3.10+ (standard library only), run
`python scripts/refresh_datasets.py`, review `git diff -- docs/datasets.json`
and submit the catalog change by pull request. Run
`python scripts/refresh_datasets.py --check` for a live read-only comparison
and `python -m unittest discover -s tests -p test_refresh_datasets.py` offline.

[Schema v2](datasets.json) requires the public datasets in the [management registry](dataset-management.json). The six
existing entries retain their GitHub producer URLs. [kapa_exam](https://github.com/kapanet-dev/kapa_exam)
owns both exam exports and the read-only difficulty archive. [kapa_runtime](https://github.com/kapanet-dev/kapa_runtime)
owns the two market exports and R-ONE.

Four datasets use separate operational sources outside `kapa_runtime`.

- `kapanet-dev/kosis-stats`
- `kapanet-dev/kapa-official-prices-standard-land`
- `kapanet-dev/kapa-official-prices-standard-house`
- `kapanet-dev/kapa-official-prices-apartment`

All four require a
root `README.md` and `manifest.json`. For these entries, `producer_type`
is `separate_operational_source` and `github_source` is null. Consumers
must check for null before rendering a GitHub link.

The reverse direction records anonymous HF observations only. Follow
`revision_url` for the exact `observed_revision`. The `sha256` map covers
raw bytes at that commit, with a 2 MiB cap per metadata file.

Only the two exam manifests are verified against each other, byte for byte.
No publisher identity, source commit, bulk file integrity or data accuracy
is certified. Repeated head observations cannot guarantee a remote lock.
If heads move, retry after publication settles. For inventory or metadata
changes, review the public layout and update EXPECTED and tests together.
Never resolve a mixed pair by editing the generated hashes.

Follow the [shared lifecycle](dataset-lifecycle.md) for every source and statistic.
