"""Integration tests for Account resource.

Note: Account endpoints may vary by API version.
These tests handle cases where endpoints are not available.
"""

from __future__ import annotations

import pytest

from kobana import KobanaClient, ResourceNotFoundError


@pytest.mark.vcr()
class TestAccountIntegration:
    """Integration tests for Account resource."""

    def test_get_current_account(self, client: KobanaClient) -> None:
        """Test getting the current account."""
        try:
            account = client.financial.account.current()
            assert account is not None
            assert account.id is not None
        except ResourceNotFoundError:
            pytest.skip("Account current endpoint not available")

    def test_get_balance(self, client: KobanaClient) -> None:
        """Test getting account balance."""
        try:
            balance = client.financial.account.balance()
            assert balance is not None
            assert isinstance(balance, dict)
        except ResourceNotFoundError:
            pytest.skip("Account balance endpoint not available")
