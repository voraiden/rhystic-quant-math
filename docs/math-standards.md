# Mathematical and research standards

## Functions
- The docstring states the formula, units, assumptions, valid input range and source.
- Invalid input raises an error instead of returning a misleading number.
- Simulations take a seed.

## Verification
- Test against something independent of the implementation: a closed form, a published table, a limiting case or a simulation with a stated tolerance.
- An expected value copied from the function's own output is not verification.

## Derivations
- Define notation, list assumptions, justify each step and state where the result fails.

## Experiments
- Write the hypothesis and decision rule before running.
- Record data source, seed, environment and commit hash.
- Count every variant tried and correct for multiple testing.
- Keep out-of-sample data untouched until the final evaluation.
- Report null and negative results.

## Status labels
Every research document carries one: `draft`, `reproduced`, `independently verified` or `retracted`. Use `independently verified` only when someone or something other than the author's own code confirmed it, and say what did.
