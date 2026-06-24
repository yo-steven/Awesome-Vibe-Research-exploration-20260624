# Awesome-Vibe-Research-exploration-20260624

This repo is a learning experiment by Steven Li based on [modelscope/Awesome-Vibe-Research](https://github.com/modelscope/Awesome-Vibe-Research).

It is not affiliated with the original project. It records one day's experiment with the codebase.

## What's different from upstream

- Added `tests/__init__.py` (empty) to make the test directory a Python package.
- Added `tests/test_update_stars.py` with unit tests for the helper functions in `update_stars.py`: `format_stars`, `parse_existing_stars`, `build_badge`, `BADGE_RE`, `fetch_stars`, and `fetch_stars_with_retry`. The tests mock external HTTP calls.
- Modified `.github/workflows/update-stars.yml` to add a step that runs the tests before committing changes.

3 files changed, roughly 120 lines added.

## Status

This repo is not maintained. Issues filed here will not be addressed. If you want the maintained version of the project, use [the upstream repo](https://github.com/modelscope/Awesome-Vibe-Research).

If something here is useful, port it upstream yourself or open an issue on the upstream repo with a link to this work.

The original project workflow files are stored in `UPSTREAM_WORKFLOWS_DISABLED/` for reference. They are not active in this snapshot.

## License

The original LICENSE file is preserved verbatim in this repository.

## Upstream attribution

Original project: modelscope/Awesome-Vibe-Research
Upstream commit at fork time: ec8267477d285fe951607a75ce9b14269be3c059
