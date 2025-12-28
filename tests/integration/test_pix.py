"""Integration tests for Pix resource.

Note: Pix endpoints may not be available for all accounts.
These tests are marked as expected to fail if the endpoint is not available.
"""

from __future__ import annotations

import pytest

from kobana import KobanaClient, ResourceNotFoundError


@pytest.mark.vcr()
class TestPixIntegration:
    """Integration tests for Pix resource."""

    def test_list_pix_charges(self, client: KobanaClient) -> None:
        """Test listing Pix charges."""
        try:
            charges = client.charge.pix.all()
            assert isinstance(charges, list)
            assert hasattr(charges, "total_count")
        except ResourceNotFoundError:
            pytest.skip("Pix endpoint not available for this account")

    def test_list_pix_with_pagination(self, client: KobanaClient) -> None:
        """Test listing Pix charges with pagination."""
        try:
            charges = client.charge.pix.all(page=1, per_page=10)
            assert isinstance(charges, list)
        except ResourceNotFoundError:
            pytest.skip("Pix endpoint not available for this account")

    def test_find_pix_charge(self, client: KobanaClient) -> None:
        """Test finding a specific Pix charge."""
        try:
            charges = client.charge.pix.all(per_page=1)
            if len(charges) == 0:
                pytest.skip("No Pix charges available for testing")

            charge_id = charges[0].id
            charge = client.charge.pix.find(charge_id)

            assert charge is not None
            assert charge.id == charge_id
        except ResourceNotFoundError:
            pytest.skip("Pix endpoint not available for this account")
