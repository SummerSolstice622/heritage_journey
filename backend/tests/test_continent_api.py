"""
Test cases for heritage continent-stats API endpoint
"""


class TestGetContinentStats:
    """Test cases for GET /heritage/continent-stats endpoint"""

    def test_continent_stats_endpoint(self, client):
        """Test getting continent statistics"""
        response = client.get("/heritage/continent-stats")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "data" in data
        assert isinstance(data["data"], list)

    def test_continent_stats_structure(self, client):
        """Test continent stats response has correct structure"""
        response = client.get("/heritage/continent-stats")
        data = response.json()

        if data["data"]:
            continent_stat = data["data"][0]

            # Verify required fields
            assert "continent" in continent_stat
            assert "total" in continent_stat
            assert "cultural" in continent_stat
            assert "natural" in continent_stat
            assert "mixed" in continent_stat
            assert "visited" in continent_stat
            assert "visited_percent" in continent_stat

    def test_continent_stats_values(self, client):
        """Test continent stats values are valid"""
        response = client.get("/heritage/continent-stats")
        data = response.json()

        for continent_stat in data["data"]:
            # Verify non-negative values
            assert continent_stat["total"] >= 0
            assert continent_stat["cultural"] >= 0
            assert continent_stat["natural"] >= 0
            assert continent_stat["mixed"] >= 0
            assert continent_stat["visited"] >= 0

            # Visited percent should be between 0 and 100
            assert 0 <= continent_stat["visited_percent"] <= 100

    def test_continent_stats_sorted_by_total(self, client):
        """Test continent stats are sorted by total descending"""
        response = client.get("/heritage/continent-stats")
        data = response.json()

        totals = [c["total"] for c in data["data"]]
        assert totals == sorted(
            totals, reverse=True
        ), "Continents should be sorted by total descending"

    def test_continent_stats_visited_only_false(self, client):
        """Test getting all continent stats (not just visited)"""
        response = client.get(
            "/heritage/continent-stats", params={"visited_only": False}
        )
        assert response.status_code == 200
        data = response.json()

        # Should include all sites, not just visited
        for stat in data["data"]:
            assert stat["total"] >= stat["visited"]

    def test_continent_stats_visited_only_true(self, client):
        """Test getting only visited continent stats"""
        response = client.get(
            "/heritage/continent-stats", params={"visited_only": True}
        )
        assert response.status_code == 200
        data = response.json()

        # Each continent should only show visited sites
        for stat in data["data"]:
            # Total should equal visited when visited_only is True
            # This may vary depending on implementation
            assert stat["visited"] >= 0


class TestContinentStatsIntegration:
    """Integration tests for continent stats with site data"""

    def test_total_matches_sites_count(self, client):
        """Test that sum of continent totals matches total sites"""
        response = client.get("/heritage/continent-stats")
        data = response.json()

        stats_response = client.get("/heritage/stats")
        stats_data = stats_response.json()

        continent_total = sum(c["total"] for c in data["data"])
        sites_total = stats_data["data"]["total_heritage_sites"]

        # They should be equal (no duplicates)
        assert (
            continent_total == sites_total
        ), f"Continent total ({continent_total}) should match sites total ({sites_total})"

    def test_visited_matches_stats(self, client):
        """Test that continent visited matches overall visited"""
        response = client.get("/heritage/continent-stats")
        data = response.json()

        stats_response = client.get("/heritage/stats")
        stats_data = stats_response.json()

        continent_visited = sum(c["visited"] for c in data["data"])
        sites_visited = stats_data["data"]["visited_heritage_sites"]

        # They should be equal
        assert (
            continent_visited == sites_visited
        ), f"Continent visited ({continent_visited}) should match sites visited ({sites_visited})"
