import pytest

from scripts.audit_dependencies import EXPECTED_SKIP, VERSION, validate_report


INVENTORY = {"pillow": VERSION, "django": "6.1.4"}
PILLOW_OK = {"name": "Pillow", "version": VERSION, "vulns": []}
DJANGO_OK = {"name": "Django", "version": "6.1.4", "vulns": []}
PILLOW_UNPUBLISHED = {"name": "Pillow", "skip_reason": EXPECTED_SKIP}


def test_source_pin_is_covered_by_osv_and_unpublished_on_pypi():
    validate_report({"dependencies": [PILLOW_UNPUBLISHED, DJANGO_OK]}, INVENTORY, "pypi")
    validate_report({"dependencies": [PILLOW_OK, DJANGO_OK]}, INVENTORY, "osv")


@pytest.mark.parametrize("service, rows", [
    ("osv", [PILLOW_UNPUBLISHED, DJANGO_OK]),
    ("pypi", [PILLOW_UNPUBLISHED, {"name": "Django", "skip_reason": "missing"}]),
    ("pypi", [PILLOW_UNPUBLISHED]),
    ("osv", [PILLOW_OK, DJANGO_OK, DJANGO_OK]),
    ("osv", [PILLOW_OK, {**DJANGO_OK, "version": "6.1.3"}]),
    ("osv", [PILLOW_OK, {**DJANGO_OK, "vulns": [{"id": "GHSA-example"}]}]),
    ("pypi", [PILLOW_UNPUBLISHED, {**DJANGO_OK, "vulns": [{"id": "GHSA-example"}]}]),
])
def test_audit_rejects_missing_skips_errors_and_findings(service, rows):
    with pytest.raises(RuntimeError):
        validate_report({"dependencies": rows}, INVENTORY, service)
