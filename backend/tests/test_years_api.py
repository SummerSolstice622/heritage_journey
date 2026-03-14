"""
Test cases for heritage years and visit-years API endpoints
"""


class TestGetYears:
    """Test cases for GET /heritage/years endpoint"""

    def test_years_endpoint(self, client):
        """Test getting inscription years"""
        response = client.get("/heritage/years")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "data" in data
        assert isinstance(data["data"], list)

    def test_years_with_country_filter(self, client):
        """Test getting years filtered by country"""
        response = client.get("/heritage/years", params={"country": "China"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_years_with_category_filter(self, client):
        """Test getting years filtered by category"""
        response = client.get("/heritage/years", params={"category": "C"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_years_values(self, client):
        """Test that years are valid"""
        response = client.get("/heritage/years")
        data = response.json()

        for year_item in data["data"]:
            year_value = (
                year_item
                if isinstance(year_item, (int, str))
                else year_item.get("year")
            )
            if year_value:
                year_int = (
                    int(year_value) if isinstance(year_value, str) else year_value
                )
                # First World Heritage site was inscribed in 1978
                assert year_int >= 1978, f"Invalid year: {year_int}"


class TestGetVisitYears:
    """Test cases for GET /heritage/visit-years endpoint"""

    def test_visit_years_endpoint(self, client):
        """Test getting visit years"""
        response = client.get("/heritage/visit-years")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "data" in data
        assert isinstance(data["data"], list)

    def test_visit_years_with_country_filter(self, client):
        """Test getting visit years filtered by country"""
        response = client.get("/heritage/visit-years", params={"country": "China"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_visit_years_with_category_filter(self, client):
        """Test getting visit years filtered by category"""
        response = client.get("/heritage/visit-years", params={"category": "C"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
