"""The calls a custom agent makes, with the model's choices written out by hand. No model needed."""

from rhystic_math.ai.core import dispatch

found = dispatch("search_functions", {"query": "kelly bet size"})
name = found["result"][0]["name"]
print("found:", name)
print(dispatch("describe_function", {"name": name})["result"]["input_schema"]["required"])
print(dispatch("call_function", {"name": name, "arguments": {"p": 0.55}}))
