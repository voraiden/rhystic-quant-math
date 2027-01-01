"""Compatibility alias for ``rhystic_math.mcp_server``."""

import sys

from rhystic_math import mcp_server as _target

if __name__ == "__main__":
    raise SystemExit(_target.main())
sys.modules[__name__] = _target
