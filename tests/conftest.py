"""Pytest configuration and fixtures for Kobana SDK tests."""

from __future__ import annotations

import os
from typing import Generator

import pytest

from kobana import KobanaClient
from kobana.configuration import Configuration
from kobana.connection import Connection


@pytest.fixture(scope="module")
def vcr_config() -> dict:
    """VCR configuration for recording/replaying HTTP interactions."""
    return {
        "filter_headers": [
            ("authorization", "Bearer FILTERED"),
            ("Authorization", "Bearer FILTERED"),
        ],
        "record_mode": "once",
        "cassette_library_dir": "tests/cassettes",
        "match_on": ["method", "scheme", "host", "port", "path", "query"],
        "decode_compressed_response": True,
    }


@pytest.fixture
def test_api_token() -> str:
    """Get test API token from environment or use a placeholder."""
    return os.getenv("KOBANA_API_TOKEN", "test-token-placeholder")


@pytest.fixture
def test_configuration(test_api_token: str) -> Configuration:
    """Create a test configuration."""
    return Configuration(
        api_token=test_api_token,
        environment="sandbox",
        api_version="v1",
        debug=False,
    )


@pytest.fixture
def test_connection(test_configuration: Configuration) -> Generator[Connection, None, None]:
    """Create a test connection."""
    connection = Connection(test_configuration)
    yield connection
    connection.close()


@pytest.fixture
def test_client(test_api_token: str) -> Generator[KobanaClient, None, None]:
    """Create a test client."""
    client = KobanaClient(
        api_token=test_api_token,
        environment="sandbox",
        api_version="v1",
    )
    yield client
    client.close()


@pytest.fixture
def mock_configuration() -> Configuration:
    """Create a mock configuration for unit tests."""
    return Configuration(
        api_token="mock-token",
        environment="sandbox",
        api_version="v1",
    )
