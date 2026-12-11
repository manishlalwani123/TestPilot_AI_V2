import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
from services.security import validate_target
import pytest


def test_adds_https_scheme(monkeypatch):
    monkeypatch.setattr("services.security.ALLOW_PRIVATE_TARGETS", True)
    assert validate_target("example.com").startswith("https://")


def test_rejects_invalid_scheme(monkeypatch):
    monkeypatch.setattr("services.security.ALLOW_PRIVATE_TARGETS", True)
    with pytest.raises(ValueError):
        validate_target("ftp://example.com")
