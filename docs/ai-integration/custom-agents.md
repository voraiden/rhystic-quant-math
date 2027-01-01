# Custom agents

```python
from rhystic_math.ai.core import DISCOVERY_TOOLS, dispatch, openai_tools

tools = openai_tools(DISCOVERY_TOOLS)          # send these to your model
result = dispatch("call_function", {"name": "kelly_bet_fraction", "arguments": {"p": 0.55}})
assert result["ok"]
```

`dispatch` never raises for a bad model request; it returns `{"ok": false, "error": ...}` for the model to read. Always bound your loop.

Static definitions are in `integrations/schemas/`, and `rhystic-ai --export jsonschema|openai|registry|openapi` prints them. See [examples/ai](../../examples/ai/).
