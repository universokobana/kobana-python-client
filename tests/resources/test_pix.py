"""Tests for Pix resource."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from kobana.connection import Connection
from kobana.resources.charge.pix import Pix


class TestPix:
    """Tests for Pix resource."""

    @pytest.fixture
    def mock_connection(self) -> MagicMock:
        """Create mock connection."""
        return MagicMock(spec=Connection)

    @pytest.fixture(autouse=True)
    def setup_resource(self, mock_connection: MagicMock) -> None:
        """Set up resource with mock connection."""
        Pix.set_connection(mock_connection)

    def test_endpoint(self) -> None:
        """Test resource endpoint."""
        assert Pix._endpoint == "/v1/pix_charges"

    def test_status_constants(self) -> None:
        """Test status constants are defined."""
        assert Pix.STATUS_PENDING == "pending"
        assert Pix.STATUS_PAID == "paid"
        assert Pix.STATUS_EXPIRED == "expired"
        assert Pix.STATUS_CANCELED == "canceled"

    def test_create(self, mock_connection: MagicMock) -> None:
        """Test creating a Pix charge."""
        mock_connection.post.return_value = {
            "id": 1,
            "amount": 50.00,
            "status": "pending",
            "qr_code": "00020126...",
        }

        pix = Pix.create(
            amount=50.00,
            customer_person_name="John Doe",
            expire_in_seconds=3600,
        )

        assert pix.id == 1
        assert pix.amount == 50.00
        assert pix.status == "pending"
        assert pix.qr_code is not None
        mock_connection.post.assert_called_once()

    def test_find(self, mock_connection: MagicMock) -> None:
        """Test finding a Pix charge."""
        mock_connection.get.return_value = {
            "id": 1,
            "amount": 50.00,
            "status": "paid",
        }

        pix = Pix.find(1)

        assert pix.id == 1
        mock_connection.get.assert_called_once_with("/v1/pix_charges/1")

    def test_all_with_filters(self, mock_connection: MagicMock) -> None:
        """Test listing Pix charges with filters."""
        mock_connection.get_list.return_value = (
            [{"id": 1}, {"id": 2}],
            {"total_count": 2, "total_pages": 1, "current_page": 1, "per_page": 25},
        )

        charges = Pix.all(
            status="pending",
            page=1,
            per_page=25,
        )

        assert len(charges) == 2
        call_kwargs = mock_connection.get_list.call_args[1]
        assert call_kwargs["params"]["status"] == "pending"

    def test_status_properties(self) -> None:
        """Test status helper properties."""
        pix = Pix(status="paid")
        assert pix.is_paid is True
        assert pix.is_pending is False
        assert pix.is_expired is False
        assert pix.is_canceled is False

        pix = Pix(status="pending")
        assert pix.is_paid is False
        assert pix.is_pending is True

        pix = Pix(status="expired")
        assert pix.is_expired is True

        pix = Pix(status="canceled")
        assert pix.is_canceled is True
