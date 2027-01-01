"""The publication check must catch secrets and personal data. Samples are assembled at run time."""

import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "publication_check", Path(__file__).resolve().parent.parent / "scripts" / "publication_check.py"
)
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


@pytest.mark.parametrize(
    "sample, expected",
    [
        ("ghp_" + "a1" * 18, "GitHub token"),
        ("AKIA" + "ABCD1234" * 2, "AWS access key"),
        ("-----BEGIN " + "RSA PRIVATE KEY-----", "private key"),
        ("password" + ' = "correct-horse-battery"', "hard-coded credential"),
        ("C:\\" + "Users\\someone\\file.txt", "local user path"),
        ("person" + "@" + "mail.test", "email address"),
    ],
)
def test_detects(sample, expected):
    assert expected in check.scan_text(sample)


def test_allows_ordinary_text():
    assert check.scan_text("kelly_fraction(p=0.55, b=1.0) and @pytest.mark") == []
    assert check.scan_text("1+x" + "@" + "users.noreply.github.com") == []


def test_blocks_restricted_names():
    assert check.blocked_name(".env") and check.blocked_name("data/prices.parquet")
    assert not check.blocked_name("data/formulas.csv")
