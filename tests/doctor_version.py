"""Which Doctor release first carries the diagnostics these tests depend on.

Doctor 0.23.2 carries azure-functions-doctor-python#643 (and #590: LangGraph adapter exports are
classified, so the required profile evaluates them) and #647 (``check_decorator_order`` is skipped
when ``azure-functions-validation`` is not declared). CI installs the latest published Doctor, so
the tests express each contract for both sides of that release.
"""

from __future__ import annotations

from importlib.metadata import version

from packaging.version import Version

DOCTOR_CARRIES_DIAGNOSTIC_FIXES = Version(version("azure-functions-doctor")) >= Version("0.23.2")
