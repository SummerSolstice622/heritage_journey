"""
Test cases for heritage export API endpoint
"""
import pytest


class TestExportSites:
    """Test cases for GET /heritage/export endpoint"""

    def test_export_default(self, client):
        """Test exporting all sites without filters"""
        response = client.get("/heritage/export")
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        # File should have content (not empty)
        assert len(response.content) > 1000, "Export file should not be empty"

    def test_export_with_country_filter(self, client):
        """Test exporting sites filtered by country"""
        response = client.get("/heritage/export", params={
            "country": "China"
        })
        assert response.status_code == 200
        assert len(response.content) > 0

    def test_export_with_category_filter(self, client):
        """Test exporting sites filtered by category"""
        response = client.get("/heritage/export", params={
            "category": "C"
        })
        assert response.status_code == 200

    def test_export_with_year_filter(self, client):
        """Test exporting sites filtered by inscription year"""
        response = client.get("/heritage/export", params={
            "date_inscribed": "1987"
        })
        assert response.status_code == 200

    def test_export_with_visited_filter(self, client):
        """Test exporting only visited sites"""
        response = client.get("/heritage/export", params={
            "visited": True
        })
        assert response.status_code == 200

    def test_export_with_combined_filters(self, client):
        """Test exporting sites with combined filters"""
        response = client.get("/heritage/export", params={
            "country": "Italy",
            "category": "C",
            "date_inscribed": "1979"
        })
        assert response.status_code == 200

    def test_export_content_type(self, client):
        """Verify export returns correct content type"""
        response = client.get("/heritage/export")
        assert response.status_code == 200
        content_type = response.headers.get("content-type")
        assert "openxmlformats" in content_type or "spreadsheetml" in content_type
