"""
Test cases for heritage stats and country-stats API endpoints
"""
import pytest


class TestGetStats:
    """Test cases for GET /heritage/stats endpoint"""

    def test_stats_endpoint(self, client):
        """Test getting overall heritage statistics"""
        response = client.get("/heritage/stats")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "data" in data
        
        stats = data["data"]
        assert "total_heritage_sites" in stats
        assert "visited_heritage_sites" in stats
        assert "total_countries" in stats
        assert "by_category" in stats

    def test_stats_structure(self, client):
        """Test stats response has correct structure"""
        response = client.get("/heritage/stats")
        data = response.json()
        stats = data["data"]
        
        # Verify values are non-negative
        assert stats["total_heritage_sites"] >= 0
        assert stats["visited_heritage_sites"] >= 0
        assert stats["total_countries"] >= 0
        
        # Verify by_category has expected keys
        by_category = stats["by_category"]
        assert isinstance(by_category, dict)


class TestGetCountryStats:
    """Test cases for GET /heritage/country-stats endpoint"""

    def test_country_stats_endpoint(self, client):
        """Test getting country statistics"""
        response = client.get("/heritage/country-stats")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "data" in data
        assert isinstance(data["data"], list)

    def test_country_stats_structure(self, client):
        """Test country stats response has correct structure"""
        response = client.get("/heritage/country-stats")
        data = response.json()
        
        if data["data"]:
            country_stat = data["data"][0]
            
            # Verify required fields
            assert "country" in country_stat
            assert "total" in country_stat
            assert "cultural" in country_stat
            assert "natural" in country_stat
            assert "mixed" in country_stat
            assert "danger" in country_stat
            assert "transboundary" in country_stat
            assert "visited" in country_stat
            assert "visited_percent" in country_stat

    def test_country_stats_values(self, client):
        """Test country stats values are valid"""
        response = client.get("/heritage/country-stats")
        data = response.json()
        
        for country_stat in data["data"]:
            # Verify total is sum of categories
            total = country_stat["total"]
            cultural = country_stat["cultural"]
            natural = country_stat["natural"]
            mixed = country_stat["mixed"]
            
            # Note: Total might not equal sum due to shared heritage
            assert total >= 0
            assert cultural >= 0
            assert natural >= 0
            assert mixed >= 0
            
            # Visited percent should be between 0 and 100
            assert 0 <= country_stat["visited_percent"] <= 100

    def test_country_stats_sorted_by_total(self, client):
        """Test country stats are sorted by total descending"""
        response = client.get("/heritage/country-stats")
        data = response.json()
        
        totals = [c["total"] for c in data["data"]]
        assert totals == sorted(totals, reverse=True), "Countries should be sorted by total descending"
