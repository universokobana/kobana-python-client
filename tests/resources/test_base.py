"""Tests for BaseResource class."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from kobana.connection import Connection
from kobana.resources.base import BaseResource, PaginatedList


class TestPaginatedList:
    """Tests for PaginatedList class."""

    def test_initialization(self) -> None:
        """Test paginated list initialization."""
        items = [1, 2, 3]
        paginated = PaginatedList(
            items,
            total_count=100,
            total_pages=10,
            current_page=1,
            per_page=10,
        )

        assert list(paginated) == [1, 2, 3]
        assert paginated.total_count == 100
        assert paginated.total_pages == 10
        assert paginated.current_page == 1
        assert paginated.per_page == 10

    def test_has_next_page(self) -> None:
        """Test has_next_page property."""
        paginated = PaginatedList([], total_pages=5, current_page=3)
        assert paginated.has_next_page is True

        paginated = PaginatedList([], total_pages=5, current_page=5)
        assert paginated.has_next_page is False

    def test_has_previous_page(self) -> None:
        """Test has_previous_page property."""
        paginated = PaginatedList([], current_page=3)
        assert paginated.has_previous_page is True

        paginated = PaginatedList([], current_page=1)
        assert paginated.has_previous_page is False


class MockResource(BaseResource):
    """Mock resource implementation for testing."""

    _endpoint = "/mock_resources"


class TestBaseResource:
    """Tests for BaseResource class."""

    @pytest.fixture
    def mock_connection(self) -> MagicMock:
        """Create mock connection."""
        return MagicMock(spec=Connection)

    @pytest.fixture(autouse=True)
    def setup_resource(self, mock_connection: MagicMock) -> None:
        """Set up test resource with mock connection."""
        MockResource.set_connection(mock_connection)

    def test_initialization(self) -> None:
        """Test resource initialization."""
        resource = MockResource(id=1, name="test")

        assert resource.id == 1
        assert resource.name == "test"
        assert resource.new_record is True
        assert resource.persisted is False

    def test_attribute_access(self) -> None:
        """Test attribute getter and setter."""
        resource = MockResource(name="original")
        assert resource.name == "original"

        resource.name = "updated"
        assert resource.name == "updated"

    def test_to_dict(self) -> None:
        """Test to_dict method."""
        resource = MockResource(id=1, name="test", value=100)
        result = resource.to_dict()

        assert result == {"id": 1, "name": "test", "value": 100}

    def test_repr(self) -> None:
        """Test string representation."""
        resource = MockResource(id=1)
        assert "<MockResource id=1>" == repr(resource)

        resource_new = MockResource(name="test")
        assert "<MockResource>" == repr(resource_new)

    def test_create(self, mock_connection: MagicMock) -> None:
        """Test create class method."""
        mock_connection.post.return_value = {"id": 1, "name": "created"}

        resource = MockResource.create(name="test")

        mock_connection.post.assert_called_once_with("/mock_resources", data={"name": "test"})
        assert resource.id == 1
        assert resource.name == "created"
        assert resource.persisted is True

    def test_find(self, mock_connection: MagicMock) -> None:
        """Test find class method."""
        mock_connection.get.return_value = {"id": 1, "name": "found"}

        resource = MockResource.find(1)

        mock_connection.get.assert_called_once_with("/mock_resources/1")
        assert resource.id == 1
        assert resource.name == "found"
        assert resource.persisted is True

    def test_all(self, mock_connection: MagicMock) -> None:
        """Test all class method."""
        mock_connection.get_list.return_value = (
            [{"id": 1, "name": "first"}, {"id": 2, "name": "second"}],
            {"total_count": 2, "total_pages": 1, "current_page": 1, "per_page": 25},
        )

        results = MockResource.all(page=1)

        assert len(results) == 2
        assert results[0].id == 1
        assert results[1].id == 2
        assert results.total_count == 2
        assert all(r.persisted for r in results)

    def test_find_by(self, mock_connection: MagicMock) -> None:
        """Test find_by class method."""
        mock_connection.get_list.return_value = (
            [{"id": 1, "name": "found"}],
            {"total_count": 1, "total_pages": 1, "current_page": 1, "per_page": 1},
        )

        resource = MockResource.find_by(name="found")

        assert resource is not None
        assert resource.name == "found"

    def test_find_by_not_found(self, mock_connection: MagicMock) -> None:
        """Test find_by returns None when not found."""
        mock_connection.get_list.return_value = (
            [],
            {"total_count": 0, "total_pages": 0, "current_page": 1, "per_page": 1},
        )

        resource = MockResource.find_by(name="nonexistent")

        assert resource is None

    def test_save_new(self, mock_connection: MagicMock) -> None:
        """Test save method for new record."""
        mock_connection.post.return_value = {"id": 1, "name": "saved"}

        resource = MockResource(name="new")
        result = resource.save()

        assert result is True
        assert resource.id == 1
        assert resource.persisted is True
        mock_connection.post.assert_called_once()

    def test_save_existing(self, mock_connection: MagicMock) -> None:
        """Test save method for existing record."""
        mock_connection.put.return_value = {"id": 1, "name": "updated"}

        resource = MockResource(id=1, name="original")
        resource._persisted = True
        resource.name = "modified"
        result = resource.save()

        assert result is True
        mock_connection.put.assert_called_once()

    def test_update(self, mock_connection: MagicMock) -> None:
        """Test update method."""
        mock_connection.put.return_value = {"id": 1, "name": "updated"}

        resource = MockResource(id=1, name="original")
        resource._persisted = True

        result = resource.update(name="new name")

        assert result is True
        assert resource.name == "updated"
        mock_connection.put.assert_called_once()

    def test_update_unpersisted_raises(self) -> None:
        """Test update raises for unpersisted record."""
        resource = MockResource(name="new")

        with pytest.raises(ValueError, match="hasn't been persisted"):
            resource.update(name="updated")

    def test_delete(self, mock_connection: MagicMock) -> None:
        """Test delete method."""
        mock_connection.delete.return_value = {}

        resource = MockResource(id=1, name="to delete")
        resource._persisted = True

        result = resource.delete()

        assert result is True
        assert resource.persisted is False
        mock_connection.delete.assert_called_once_with("/mock_resources/1")

    def test_delete_unpersisted_raises(self) -> None:
        """Test delete raises for unpersisted record."""
        resource = MockResource(name="new")

        with pytest.raises(ValueError, match="hasn't been persisted"):
            resource.delete()

    def test_connection_not_set_raises(self) -> None:
        """Test that accessing connection without setting it raises error."""
        # Reset connection
        MockResource._connection = None

        with pytest.raises(RuntimeError, match="Connection not set"):
            MockResource.get_connection()
