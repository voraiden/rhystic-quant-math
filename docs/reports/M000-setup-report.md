# M000 setup and validation report

Date: 2026-12-31. Prepared by Claude (AI) under the maintainer's direction.

## Baseline
- Upstream: `51bodila/quant-trading-math`, commit `19e52378e8ac499bd833d51c35bb6efbadf4315c`
- The fork's `main` was at the same commit before any change.
- Remotes: `origin` is this repository; `upstream` is fetch-only (push URL disabled).

## Environment
Windows 11, Git 2.56.1, Python 3.12.10, GitHub CLI 2.108.0 (installed during setup). Virtual environment kept outside the synced working folder. Versions pinned in `requirements-lock.txt`.

## Validation (local)
| Check | Result |
|---|---|
| Untouched baseline test suite | 226 passed |
| Test suite after changes | 234 passed (226 inherited, 8 new) |
| Clean environment from the lock file, non-editable install | 234 passed |
| Publication check, files and full history | 0 problems |
| Source and wheel build | Succeeded, with a setuptools deprecation warning about the `license` field |
| Ruff on new Python files | Passed (inherited code not linted) |
| Relative Markdown links | None broken |
| Six README example values | Match the library output |

## Not verified
- The mathematical correctness of the inherited implementations has not been independently reviewed.
- The upstream claim that every number on the formula sheet is covered by a test was not checked.
- Python 3.10 and 3.13 and Linux are covered only by CI, not run locally.
- The publication check matches patterns only.

## Repository independence
The repository is currently a fork. No command-line or REST method for detaching it was found. GitHub offers it in the web interface: repository **Settings**, **General**, **Danger Zone**, **Leave fork network**. See [GitHub's documentation](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks/detaching-a-fork). It is irreversible and left to the maintainer. Deleting and recreating the repository is not needed and was not done.

## Open items
- [x] Push to GitHub
- [ ] Confirm CI passes
- [x] Set repository description and topics, clear the upstream homepage link, enable Issues
- [ ] Maintainer: leave the fork network
- [ ] Maintainer: upload `assets/brand/social-preview.png` as the social preview (Settings, General)
