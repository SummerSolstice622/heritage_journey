"""
Test cases for heritage categories API endpoint
"""


class TestGetCategories:
    """Test cases for GET /heritage/categories endpoint"""

    def test_categories_endpoint(self, client):
        """Test getting heritage categories"""
        response = client.get("/heritage/categories")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "data" in data
        assert isinstance(data["data"], list)

    def test_categories_with_country_filter(self, client):
        """Test getting categories filtered by country"""
        response = client.get("/heritage/categories", params={"country": "China"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_categories_with_year_filter(self, client):
        """Test getting categories filtered by inscription year"""
        response = client.get("/heritage/categories", params={"date_inscribed": "1987"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_categories_with_visited_filter(self, client):
        """Test getting categories filtered by visited status"""
        response = client.get("/heritage/categories", params={"visited": True})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_categories_values(self, client):
        """Test that categories are valid"""
        response = client.get("/heritage/categories")
        data = response.json()

        valid_categories = ["C", "N", "M", "C/N"]  # Cultural, Natural, Mixed
        for cat_item in data["data"]:
            cat_value = (
                cat_item if isinstance(cat_item, str) else cat_item.get("category")
            )
            if cat_value:
                # Some variation in category naming might exist
                assert any(
                    valid in cat_value for valid in valid_categories
                ), f"Invalid category: {cat_value}"
