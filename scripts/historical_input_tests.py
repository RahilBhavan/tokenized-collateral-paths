"""Fixture policy shared by the Python replay suites."""

from os import environ
from unittest import skipUnless


def historical_inputs(directory):
    return skipUnless(
        environ.get("REQUIRE_HISTORICAL_INPUTS") == "1" or directory.exists() or directory.is_symlink(),
        "Missing ignored historical inputs directory",
    )
