"""Tests for BankBilletAccount resource."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from kobana.connection import Connection
from kobana.resources.financial.bank_billet_account import BankBilletAccount


class TestBankBilletAccount:
    """Tests for BankBilletAccount resource."""

    @pytest.fixture
    def mock_connection(self) -> MagicMock:
        """Create mock connection."""
        return MagicMock(spec=Connection)

    @pytest.fixture(autouse=True)
    def setup_resource(self, mock_connection: MagicMock) -> None:
        """Set up resource with mock connection."""
        BankBilletAccount.set_connection(mock_connection)

    def test_endpoint(self) -> None:
        """Test resource endpoint."""
        assert BankBilletAccount._endpoint == "/v1/bank_billet_accounts"

    def test_status_constants(self) -> None:
        """Test status constants are defined."""
        assert BankBilletAccount.STATUS_PENDING == "pending"
        assert BankBilletAccount.STATUS_HOMOLOGATING == "homologating"
        assert BankBilletAccount.STATUS_ACTIVE == "active"
        assert BankBilletAccount.STATUS_INACTIVE == "inactive"

    def test_create(self, mock_connection: MagicMock) -> None:
        """Test creating a bank billet account."""
        mock_connection.post.return_value = {
            "id": 1,
            "bank_contract_slug": "bradesco-bs-9",
            "beneficiary_name": "My Company",
            "status": "pending",
        }

        account = BankBilletAccount.create(
            bank_contract_slug="bradesco-bs-9",
            beneficiary_name="My Company",
            beneficiary_cnpj_cpf="12.345.678/0001-90",
        )

        assert account.id == 1
        assert account.bank_contract_slug == "bradesco-bs-9"
        assert account.status == "pending"
        mock_connection.post.assert_called_once()

    def test_find(self, mock_connection: MagicMock) -> None:
        """Test finding a bank billet account."""
        mock_connection.get.return_value = {
            "id": 1,
            "bank_contract_slug": "bradesco-bs-9",
            "status": "active",
        }

        account = BankBilletAccount.find(1)

        assert account.id == 1
        mock_connection.get.assert_called_once_with("/v1/bank_billet_accounts/1")

    def test_all_with_filters(self, mock_connection: MagicMock) -> None:
        """Test listing accounts with filters."""
        mock_connection.get_list.return_value = (
            [{"id": 1}, {"id": 2}],
            {"total_count": 2, "total_pages": 1, "current_page": 1, "per_page": 25},
        )

        accounts = BankBilletAccount.all(status="active", page=1)

        assert len(accounts) == 2
        call_kwargs = mock_connection.get_list.call_args[1]
        assert call_kwargs["params"]["status"] == "active"

    def test_ask_homologation(self, mock_connection: MagicMock) -> None:
        """Test requesting homologation."""
        mock_connection.get.return_value = {"id": 1, "status": "homologating"}

        account = BankBilletAccount(id=1, status="pending")
        account._persisted = True

        result = account.ask_homologation()

        assert result is True
        assert account.status == "homologating"
        mock_connection.get.assert_called_once_with("/v1/bank_billet_accounts/1/ask")

    def test_validate(self, mock_connection: MagicMock) -> None:
        """Test validating an account."""
        mock_connection.put.return_value = {"id": 1, "status": "active"}

        account = BankBilletAccount(id=1, status="homologating")
        account._persisted = True

        result = account.validate()

        assert result is True
        assert account.status == "active"
        mock_connection.put.assert_called_once_with("/v1/bank_billet_accounts/1/validate")

    def test_set_default(self, mock_connection: MagicMock) -> None:
        """Test setting account as default."""
        mock_connection.put.return_value = {"id": 1, "is_default": True}

        account = BankBilletAccount(id=1, is_default=False)
        account._persisted = True

        result = account.set_default()

        assert result is True
        assert account.is_default is True
        mock_connection.put.assert_called_once_with("/v1/bank_billet_accounts/1/set_default")

    def test_status_properties(self) -> None:
        """Test status helper properties."""
        account = BankBilletAccount(status="active")
        assert account.is_active is True
        assert account.is_pending is False
        assert account.is_homologating is False

        account = BankBilletAccount(status="pending")
        assert account.is_pending is True
        assert account.is_active is False

        account = BankBilletAccount(status="homologating")
        assert account.is_homologating is True

    def test_ask_homologation_unpersisted_raises(self) -> None:
        """Test ask_homologation raises for unpersisted account."""
        account = BankBilletAccount(bank_contract_slug="test")

        with pytest.raises(ValueError, match="hasn't been persisted"):
            account.ask_homologation()

    def test_validate_unpersisted_raises(self) -> None:
        """Test validate raises for unpersisted account."""
        account = BankBilletAccount(bank_contract_slug="test")

        with pytest.raises(ValueError, match="hasn't been persisted"):
            account.validate()

    def test_set_default_unpersisted_raises(self) -> None:
        """Test set_default raises for unpersisted account."""
        account = BankBilletAccount(bank_contract_slug="test")

        with pytest.raises(ValueError, match="hasn't been persisted"):
            account.set_default()
