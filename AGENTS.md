# Instructions for AI agents

Read `RESUME.md` first and update it before stopping.

## Layout
- `rhystic_math/<division>.py`: public interface.
- `rhystic_math/native/`: new Rhystic implementations. `rhystic_math/metadata/`: one registry entry per function.
- `rhystic_math/_inherited/`: upstream code. Change only to fix a verified defect, and record it.
- `qtmath/`: aliases only. Never add logic.
- `rhystic_math/ai/`: integration layer. No math here; it must keep calling the division functions.
- `docs/divisions/`, `data/`: notes and formula data.

## Commands
- `pip install -e ".[dev]"`
- `pytest -q`
- `python scripts/generate_docs.py` after changing functions, docstrings or formula data
- `python scripts/publication_check.py --history` before publishing

## Rules
- Work only inside this repository.
- Never fabricate results, citations or credentials.
- Log every contribution and its AI assistance in `docs/contributions.md`.
- Keep `LICENSE`, history and attribution intact.
- Follow `BRAND_GUIDELINES.md` and `docs/math-standards.md`.
- No repository deletion, history rewrite or paid service without the maintainer's approval.
