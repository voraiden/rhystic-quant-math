"""The strategy check command; the implementation is in ``rhystic_math._inherited.check``."""

import sys

from rhystic_math._inherited import check as _target

if __name__ == "__main__":
    raise SystemExit(_target.main())
sys.modules[__name__] = _target
