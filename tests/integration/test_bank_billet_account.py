"""Integration tests for BankBilletAccount resource."""

from __future__ import annotations

import pytest

from kobana import KobanaClient


@pytest.mark.vcr()
class TestBankBilletAccountIntegration:
    """Integration tests for BankBilletAccount resource."""

    def test_list_accounts(self, client: KobanaClient) -> None:
        """Test listing bank billet accounts."""
        accounts = client.financial.bank_billet_account.all()

        assert isinstance(accounts, list)
        # Check pagination attributes
        assert hasattr(accounts, "total_count")
        assert hasattr(accounts, "current_page")

    def test_list_accounts_with_pagination(self, client: KobanaClient) -> None:
        """Test listing accounts with pagination."""
        accounts = client.financial.bank_billet_account.all(page=1, per_page=5)

        assert isinstance(accounts, list)
        assert accounts.per_page == 5
        assert accounts.current_page == 1

    def test_find_account(self, client: KobanaClient) -> None:
        """Test finding a specific account."""
        # First, list accounts to get an ID
        accounts = client.financial.bank_billet_account.all(per_page=1)

        if len(accounts) == 0:
            pytest.skip("No bank billet accounts available for testing")

        account_id = accounts[0].id
        account = client.financial.bank_billet_account.find(account_id)

        assert account is not None
        assert account.id == account_id
        assert account.persisted is True

    def test_account_attributes(self, client: KobanaClient) -> None:
        """Test that account has expected attributes."""
        accounts = client.financial.bank_billet_account.all(per_page=1)

        if len(accounts) == 0:
            pytest.skip("No bank billet accounts available for testing")

        account = accounts[0]

        # Check common attributes exist
        assert hasattr(account, "id")
        assert hasattr(account, "bank_contract_slug")
        assert hasattr(account, "status")
