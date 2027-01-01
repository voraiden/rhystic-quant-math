"""Start the REST API on a free port, call it once, and stop it."""

import json
import threading
import urllib.request

from rhystic_math.ai.rest import make_server

server = make_server(port=0)
threading.Thread(target=server.serve_forever, daemon=True).start()
try:
    request = urllib.request.Request(
        f"http://127.0.0.1:{server.server_port}/functions/kelly_bet_fraction",
        data=json.dumps({"p": 0.55}).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=10) as response:
        print(json.load(response))
finally:
    server.shutdown()
    server.server_close()
