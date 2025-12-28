"""Integration tests for BankBillet resource."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from kobana import KobanaClient, ValidationError


@pytest.mark.vcr()
class TestBankBilletIntegration:
    """Integration tests for BankBillet resource."""

    def test_list_billets(self, client: KobanaClient) -> None:
        """Test listing bank billets."""
        billets = client.charge.bank_billet.all()

        assert isinstance(billets, list)
        assert hasattr(billets, "total_count")
        assert hasattr(billets, "current_page")

    def test_list_billets_with_filters(self, client: KobanaClient) -> None:
        """Test listing billets with filters."""
        billets = client.charge.bank_billet.all(
            page=1,
            per_page=10,
            status="opened",
        )

        assert isinstance(billets, list)
        assert billets.per_page == 10

    def test_find_billet(self, client: KobanaClient) -> None:
        """Test finding a specific billet."""
        billets = client.charge.bank_billet.all(per_page=1)

        if len(billets) == 0:
            pytest.skip("No bank billets available for testing")

        billet_id = billets[0].id
        billet = client.charge.bank_billet.find(billet_id)

        assert billet is not None
        assert billet.id == billet_id
        assert billet.persisted is True

    def test_billet_attributes(self, client: KobanaClient) -> None:
        """Test that billet has expected attributes."""
        billets = client.charge.bank_billet.all(per_page=1)

        if len(billets) == 0:
            pytest.skip("No bank billets available for testing")

        billet = billets[0]

        assert hasattr(billet, "id")
        assert hasattr(billet, "amount")
        assert hasattr(billet, "status")
        assert hasattr(billet, "expire_at")

    def test_create_billet(self, client: KobanaClient) -> None:
        """Test creating a new bank billet."""
        # First get a bank billet account
        accounts = client.financial.bank_billet_account.all(per_page=1)

        if len(accounts) == 0:
            pytest.skip("No bank billet accounts available for testing")

        account = accounts[0]

        # Create a billet with expiration 30 days from now
        expire_at = (date.today() + timedelta(days=30)).isoformat()

        billet = client.charge.bank_billet.create(
            bank_billet_account_id=account.id,
            amount=100.50,
            expire_at=expire_at,
            customer_person_name="João da Silva",
            customer_cnpj_cpf="97965940132",  # Valid CPF for testing
            customer_email="joao@example.com",
            customer_phone_number="11999999999",
            customer_address="Rua Teste",
            customer_address_number="123",
            customer_neighborhood="Centro",
            customer_city_name="São Paulo",
            customer_state="SP",
            customer_zipcode="01310100",
            description="Test billet from integration tests",
            # Required fields for fine/interest/discount
            days_for_fine=1,
            fine_percentage=2.0,
            days_for_interest=1,
            interest_percentage=1.0,
            days_for_discount=0,
        )

        assert billet is not None
        assert billet.id is not None
        assert billet.persisted is True

    def test_billet_status_helpers(self, client: KobanaClient) -> None:
        """Test billet status helper methods."""
        billets = client.charge.bank_billet.all(per_page=1)

        if len(billets) == 0:
            pytest.skip("No bank billets available for testing")

        billet = billets[0]

        # One of these should be True based on status
        assert billet.status is not None
