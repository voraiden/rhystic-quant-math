"""Compatibility alias for ``rhystic_math.check``."""

import sys

from rhystic_math import check as _target

if __name__ == "__main__":
    raise SystemExit(_target.main())
sys.modules[__name__] = _target
