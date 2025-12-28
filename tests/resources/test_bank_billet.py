"""Tests for BankBillet resource."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from kobana.connection import Connection
from kobana.resources.charge.bank_billet import BankBillet


class TestBankBillet:
    """Tests for BankBillet resource."""

    @pytest.fixture
    def mock_connection(self) -> MagicMock:
        """Create mock connection."""
        return MagicMock(spec=Connection)

    @pytest.fixture(autouse=True)
    def setup_resource(self, mock_connection: MagicMock) -> None:
        """Set up resource with mock connection."""
        BankBillet.set_connection(mock_connection)

    def test_endpoint(self) -> None:
        """Test resource endpoint."""
        assert BankBillet._endpoint == "/v1/bank_billets"

    def test_status_constants(self) -> None:
        """Test status constants are defined."""
        assert BankBillet.STATUS_GENERATING == "generating"
        assert BankBillet.STATUS_OPENED == "opened"
        assert BankBillet.STATUS_PAID == "paid"
        assert BankBillet.STATUS_CANCELED == "canceled"
        assert BankBillet.STATUS_OVERDUE == "overdue"

    def test_create(self, mock_connection: MagicMock) -> None:
        """Test creating a bank billet."""
        mock_connection.post.return_value = {
            "id": 1,
            "amount": 100.00,
            "status": "generating",
            "customer_person_name": "John Doe",
        }

        billet = BankBillet.create(
            amount=100.00,
            customer_person_name="John Doe",
            bank_billet_account_id=1,
        )

        assert billet.id == 1
        assert billet.amount == 100.00
        assert billet.status == "generating"
        mock_connection.post.assert_called_once()

    def test_find(self, mock_connection: MagicMock) -> None:
        """Test finding a bank billet."""
        mock_connection.get.return_value = {
            "id": 1,
            "amount": 100.00,
            "status": "opened",
        }

        billet = BankBillet.find(1)

        assert billet.id == 1
        mock_connection.get.assert_called_once_with("/v1/bank_billets/1")

    def test_all_with_filters(self, mock_connection: MagicMock) -> None:
        """Test listing billets with filters."""
        mock_connection.get_list.return_value = (
            [{"id": 1}, {"id": 2}],
            {"total_count": 2, "total_pages": 1, "current_page": 1, "per_page": 25},
        )

        billets = BankBillet.all(
            status="opened",
            bank_billet_account_id=1,
            page=1,
            per_page=25,
        )

        assert len(billets) == 2
        call_kwargs = mock_connection.get_list.call_args[1]
        assert call_kwargs["params"]["status"] == "opened"
        assert call_kwargs["params"]["bank_billet_account_id"] == 1

    def test_cancel(self, mock_connection: MagicMock) -> None:
        """Test canceling a bank billet."""
        mock_connection.put.return_value = {"id": 1, "status": "canceled"}

        billet = BankBillet(id=1, status="opened")
        billet._persisted = True

        result = billet.cancel()

        assert result is True
        assert billet.status == "canceled"
        mock_connection.put.assert_called_once_with("/v1/bank_billets/1/cancel")

    def test_cancel_unpersisted_raises(self) -> None:
        """Test cancel raises for unpersisted billet."""
        billet = BankBillet(amount=100)

        with pytest.raises(ValueError, match="hasn't been persisted"):
            billet.cancel()

    def test_duplicate(self, mock_connection: MagicMock) -> None:
        """Test duplicating a bank billet."""
        mock_connection.post.return_value = {
            "id": 2,
            "amount": 150.00,
            "expire_at": "2024-12-31",
        }

        billet = BankBillet(id=1, amount=100.00)
        billet._persisted = True

        new_billet = billet.duplicate(expire_at="2024-12-31", amount=150.00)

        assert new_billet.id == 2
        assert new_billet.amount == 150.00
        assert new_billet.persisted is True
        mock_connection.post.assert_called_once_with(
            "/v1/bank_billets/1/duplicate",
            data={"expire_at": "2024-12-31", "amount": 150.00},
        )

    def test_status_properties(self) -> None:
        """Test status helper properties."""
        billet = BankBillet(status="paid")
        assert billet.is_paid is True
        assert billet.is_opened is False
        assert billet.is_canceled is False
        assert billet.is_overdue is False

        billet = BankBillet(status="opened")
        assert billet.is_paid is False
        assert billet.is_opened is True

        billet = BankBillet(status="canceled")
        assert billet.is_canceled is True

        billet = BankBillet(status="overdue")
        assert billet.is_overdue is True
