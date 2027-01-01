# Plain-text instructions

For a model that cannot call tools, you run the functions and paste the results. Paste this first:

```text
You are helping with quantitative finance using the Rhystic Math Python library.
Do not compute numbers yourself. When you need a value, reply with one line of Python in the form
    rm.function_name(parameter=value)
and wait for me to paste the output. Rates and volatilities are decimals; time is in years unless stated.
State the main assumption behind each result. If my inputs are invalid, say so instead of changing them.
```

Then attach [`llms.txt`](../../llms.txt) so it knows the function names. Run each line yourself:

```bash
python -c "import rhystic_math as rm; print(rm.kelly_bet_fraction(p=0.55))"
```

Read each line before running it and run only `rm.` calls.

For a small local model, `rhystic-ai --mode text` automates this safely.
