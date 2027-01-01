# Contributing to Rhystic Math

Verification of existing functions, corrections, derivations and clearly scoped additions are welcome.

## Workflow
1. Set up as in [installation](docs/installation.md).
2. Put new functions in the relevant division module, with a docstring stating formula, units, assumptions and source, and add the name to `__all__`.
3. Add tests with expected values from an independent source.
4. Run `python scripts/generate_docs.py`, `pytest -q` and `python scripts/publication_check.py`.
5. Add a row to [contribution records](docs/contributions.md) and an entry in [CHANGELOG.md](CHANGELOG.md).

## Standards
[Mathematical standards](docs/math-standards.md), [verification levels](docs/verification.md) and [brand guidelines](BRAND_GUIDELINES.md).

## Honesty
Cite sources, disclose AI assistance, report failures and null results, and make no performance promises.

## Never commit
Credentials, private or licensed data, personal financial information or private notes. Use `local_data/` or `private/`, which Git ignores.

Contact the maintainer to agree on written terms before submitting code. See [LICENSE](LICENSE).
