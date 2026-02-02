"""
Test cases for fund export API endpoint
"""


class TestExportFunds:
    """Test cases for GET /fund/export endpoint"""

    def test_export_default(self, client):
        """Test exporting all funds"""
        response = client.get("/fund/export")
        assert response.status_code == 200
        assert (
            response.headers["content-type"]
            == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    def test_export_with_index_filter(self, client):
        """Test exporting funds filtered by index"""
        response = client.get("/fund/export", params={"index_names": "纳斯达克100"})
        assert response.status_code == 200

    def test_export_with_fund_type_filter(self, client):
        """Test exporting funds filtered by fund type"""
        response = client.get("/fund/export", params={"fund_type": "场内"})
        assert response.status_code == 200

    def test_export_with_combined_filters(self, client):
        """Test exporting funds with combined filters"""
        response = client.get(
            "/fund/export",
            params={
                "fund_type": "场外",
                "category": "A",
                "currency": "人民币",
                "index_names": "纳斯达克100",
            },
        )
        assert response.status_code == 200

    def test_export_empty_result(self, client):
        """Test exporting with filters that return no results"""
        response = client.get("/fund/export", params={"index_names": "不存在的指数"})
        # Should still return 200 but with empty excel
        assert response.status_code == 200
