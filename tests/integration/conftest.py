"""Pytest configuration for integration tests with VCR."""

from __future__ import annotations

import os
from typing import Generator

import pytest

from kobana import KobanaClient


@pytest.fixture(scope="module")
def vcr_config() -> dict:
    """VCR configuration for recording/replaying HTTP interactions."""
    return {
        "filter_headers": [
            ("authorization", "FILTERED"),
            ("Authorization", "FILTERED"),
        ],
        "record_mode": "once",
        "cassette_library_dir": "tests/integration/cassettes",
        "match_on": ["method", "scheme", "host", "port", "path", "query"],
        "decode_compressed_response": True,
    }


@pytest.fixture(scope="module")
def client() -> Generator[KobanaClient, None, None]:
    """Create a client for integration tests."""
    api_token = os.getenv("KOBANA_API_TOKEN")
    if not api_token:
        pytest.skip("KOBANA_API_TOKEN not set")

    client = KobanaClient(
        api_token=api_token,
        environment="sandbox",
        debug=True,
    )
    yield client
    client.close()
