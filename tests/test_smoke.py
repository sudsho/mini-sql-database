"""Guard the offline smoke script from the pytest suite.

`scripts/smoke.py` is the standalone offline demo (see `make smoke`). This test
just makes sure its assertions keep passing as part of the normal test run.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import smoke


def test_smoke_core():
    smoke.smoke_core()


def test_smoke_example_script():
    smoke.smoke_example_script()
