"""Temporary regression test (remove when upgrading Pillow)."""
from scripts.check_pillow_source_pin import verify_provenance, verify_regression


def test_verified_pillow_source():
    verify_provenance()
    verify_regression()
