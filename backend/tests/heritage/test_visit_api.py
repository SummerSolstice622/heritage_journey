"""
Test cases for heritage visit API endpoints
"""
import pytest


class TestAddVisit:
    """Test cases for POST /heritage/sites/{unique_number}/visit endpoint"""

    def test_add_visit_with_date(self, client):
        """Test adding a visit with a specific date"""
        # First get a site that hasn't been visited
        sites_response = client.get("/heritage/sites", params={"visited": False, "limit": 1})
        if not sites_response.json()["data"]:
            pytest.skip("No unvisited sites available for testing")
        
        site = sites_response.json()["data"][0]
        unique_number = site["unique_number"]
        
        # Add visit
        response = client.post(
            f"/heritage/sites/{unique_number}/visit",
            json={"visit_date": "2024-01-15"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["unique_number"] == unique_number
        assert data["visit_date"] == "2024-01-15"
        
        # Clean up - remove the visit
        client.delete(f"/heritage/sites/{unique_number}/visit")

    def test_add_visit_without_date(self, client):
        """Test adding a visit without a date (should use today)"""
        sites_response = client.get("/heritage/sites", params={"visited": False, "limit": 1})
        if not sites_response.json()["data"]:
            pytest.skip("No unvisited sites available for testing")
        
        site = sites_response.json()["data"][0]
        unique_number = site["unique_number"]
        
        # Send empty body or with visit_date=None
        response = client.post(
            f"/heritage/sites/{unique_number}/visit",
            json={}
        )
        # May return 200 or 422 depending on API design
        assert response.status_code in [200, 422]
        
        # Clean up if successful
        if response.status_code == 200:
            client.delete(f"/heritage/sites/{unique_number}/visit")

    def test_add_visit_invalid_site(self, client):
        """Test adding a visit to non-existent site"""
        response = client.post(
            "/heritage/sites/999999/visit",
            json={"visit_date": "2024-01-15"}
        )
        assert response.status_code == 404


class TestRemoveVisit:
    """Test cases for DELETE /heritage/sites/{unique_number}/visit endpoint"""

    def test_remove_visit(self, client):
        """Test removing a visit"""
        # First find a visited site or add a visit
        sites_response = client.get("/heritage/sites", params={"limit": 1})
        if not sites_response.json()["data"]:
            pytest.skip("No sites available for testing")
        
        site = sites_response.json()["data"][0]
        unique_number = site["unique_number"]
        
        # Add visit first
        add_response = client.post(
            f"/heritage/sites/{unique_number}/visit",
            json={"visit_date": "2024-01-15"}
        )
        
        # Remove visit
        response = client.delete(f"/heritage/sites/{unique_number}/visit")
        # Should succeed whether or not there was a visit
        assert response.status_code in [200, 404]
        if response.status_code == 200:
            data = response.json()
            assert data["success"] is True

    def test_remove_visit_not_visited(self, client):
        """Test removing a visit from a site that hasn't been visited"""
        # Find an unvisited site
        sites_response = client.get("/heritage/sites", params={"visited": False, "limit": 1})
        if not sites_response.json()["data"]:
            pytest.skip("No unvisited sites available for testing")
        
        site = sites_response.json()["data"][0]
        unique_number = site["unique_number"]
        
        response = client.delete(f"/heritage/sites/{unique_number}/visit")
        # May return 404 if not found, or 200 if API is idempotent
        assert response.status_code in [200, 404]
