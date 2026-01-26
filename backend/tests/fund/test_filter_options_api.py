"""
Test cases for fund filter options API endpoint
"""
import pytest


class TestFilterOptions:
    """Test cases for GET /fund/filter-options endpoint"""

    def test_default_filter_options(self, client):
        """Test getting filter options without parameters"""
        response = client.get("/fund/filter-options")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "indices" in data
        assert "fund_types" in data
        assert "categories" in data
        assert "currencies" in data

    def test_filter_options_for_exchange(self, client):
        """Test getting filter options for exchange funds"""
        response = client.get("/fund/filter-options", params={"fund_type": "场内"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert isinstance(data["indices"], list)

    def test_filter_options_for_otc(self, client):
        """Test getting filter options for OTC funds"""
        response = client.get("/fund/filter-options", params={"fund_type": "LOF,场外"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert isinstance(data["categories"], list)
        assert isinstance(data["currencies"], list)


class TestAvailableCategories:
    """Test cases for GET /fund/available-categories endpoint"""

    def test_available_categories(self, client):
        """Test getting available categories"""
        response = client.get("/fund/available-categories")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "categories" in data
        assert isinstance(data["categories"], list)

    def test_available_categories_with_index(self, client):
        """Test getting available categories for specific index"""
        response = client.get("/fund/available-categories", params={
            "index_names": "纳斯达克100"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True


class TestAvailableCurrencies:
    """Test cases for GET /fund/available-currencies endpoint"""

    def test_available_currencies(self, client):
        """Test getting available currencies"""
        response = client.get("/fund/available-currencies")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "currencies" in data
        assert isinstance(data["currencies"], list)

    def test_available_currencies_with_category(self, client):
        """Test getting available currencies for specific category"""
        response = client.get("/fund/available-currencies", params={
            "category": "A"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
