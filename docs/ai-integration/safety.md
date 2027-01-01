# What is checked between a model and the mathematics

A local model once turned a negative volatility into a positive one and reported a price. Instructions in a
prompt do not prevent that reliably, so these checks are in code.

## Every interface (Python boundary used by MCP, REST and the agent)
- Unknown, missing, wrongly typed, non-finite or oversized arguments are rejected.
- Numbers passed as strings are rejected.
- Domain errors (negative volatility, impossible probabilities, malformed, singular or ill-conditioned
  covariance matrices, too few observations) are rejected by the function. Nothing is clipped or repaired.
- Errors are labelled `invalid_input`, `math_domain` or `software_error`.

## `rhystic-ai` only, because only it sees your request
| Code | Meaning |
|---|---|
| `possible_sign_change` | The model passed the negation of a number you gave. |
| `unsupported_value` | The model passed a number not found in your question or an earlier one. |
| `value_substitution` | After a math error, the model tried a different value for one of yours. |

A blocked call does not run. The answer ends with a notice written by code, not by the model. Each question
is recorded (request, proposed, validated and rejected arguments, result, warnings, status) in
`~/.rhystic-math/logs`; read it with `rhystic-ai --review`. `--no-log` turns the record off.
`--allow-inferred` downgrades `unsupported_value` to a warning.

## Limits
- MCP and REST receive arguments, not your question. Your client is responsible for the last table.
- The checks compare numbers. A value placed in the wrong parameter, a wrong choice of function, or a wrong
  sentence in the model's explanation is not detected. Read the listed arguments.
- Only some phrasings are understood (percent, basis points, days, weeks, months, quarters, the words one
  to twelve). Others are blocked and you will be asked to restate them.
- Small whole numbers in your question can coincide with an invented value.

## Live results
[Adversarial runs, 2026-12-31](../reports/M003-adversarial-runs.md).
