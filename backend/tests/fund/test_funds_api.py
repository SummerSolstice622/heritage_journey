"""
Test cases for fund /funds API endpoint
Each test verifies the response matches the filter conditions
"""


class TestGetFunds:
    """Test cases for GET /fund/funds endpoint"""

    def test_default_params(self, client):
        """Test with default parameters"""
        response = client.get("/fund/funds")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "data" in data
        assert "pagination" in data
        assert "stats" in data

    def test_with_exchange_fund_type(self, client):
        """Test filtering by 场内 fund type"""
        response = client.get("/fund/funds", params={"fund_type": "场内"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        # Verify all returned funds are 场内 type
        for fund in data["data"]:
            assert (
                fund["fund_type"] == "场内"
            ), f"Expected 场内, got {fund['fund_type']}"

    def test_with_otc_fund_type(self, client):
        """Test filtering by 场外 fund type"""
        response = client.get("/fund/funds", params={"fund_type": "场外"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        # Verify all returned funds are 场外 type
        for fund in data["data"]:
            assert (
                fund["fund_type"] == "场外"
            ), f"Expected 场外, got {fund['fund_type']}"

    def test_with_lof_fund_type(self, client):
        """Test filtering by LOF fund type"""
        response = client.get("/fund/funds", params={"fund_type": "LOF"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        # Verify all returned funds are LOF type
        for fund in data["data"]:
            assert fund["fund_type"] == "LOF", f"Expected LOF, got {fund['fund_type']}"

    def test_with_index_filter(self, client):
        """Test filtering by index name"""
        response = client.get("/fund/funds", params={"index_names": "纳斯达克100"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        # Verify all returned funds track the specified index
        for fund in data["data"]:
            assert "纳斯达克100" in fund.get(
                "index_name", ""
            ) or "纳斯达克" in fund.get("name", "")

    def test_with_category_filter(self, client):
        """Test filtering by category (A/C)"""
        response = client.get("/fund/funds", params={"category": "A"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        # Verify all returned funds have the specified category
        for fund in data["data"]:
            assert (
                fund.get("category") == "A"
            ), f"Expected A, got {fund.get('category')}"

    def test_with_currency_filter(self, client):
        """Test filtering by currency"""
        response = client.get("/fund/funds", params={"currency": "人民币"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        # Verify all returned funds have the specified currency
        for fund in data["data"]:
            assert (
                fund.get("currency") == "人民币"
            ), f"Expected 人民币, got {fund.get('currency')}"

    def test_with_search(self, client):
        """Test search functionality"""
        response = client.get("/fund/funds", params={"search": "纳斯达克"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        # Verify all returned funds contain the search term
        for fund in data["data"]:
            name_lower = fund.get("name", "").lower()
            assert (
                "纳斯达克" in fund.get("name", "")
                or "nasdaq" in name_lower
                or "纳斯达克" in fund.get("index_name", "")
            )

    def test_pagination(self, client):
        """Test pagination parameters"""
        # Get first page
        response1 = client.get("/fund/funds", params={"page": 1, "limit": 5})
        assert response1.status_code == 200
        data1 = response1.json()
        assert data1["success"] is True
        assert data1["pagination"]["page"] == 1
        assert data1["pagination"]["limit"] == 5

        # Get second page
        response2 = client.get("/fund/funds", params={"page": 2, "limit": 5})
        assert response2.status_code == 200
        data2 = response2.json()
        assert data2["success"] is True
        assert data2["pagination"]["page"] == 2

        # Verify different funds on different pages
        codes1 = {f["code"] for f in data1["data"]}
        codes2 = {f["code"] for f in data2["data"]}
        assert len(codes1 & codes2) == 0, "Pages should have different funds"

    def test_sorting_asc(self, client):
        """Test ascending sort"""
        response = client.get(
            "/fund/funds", params={"sort_by": "name", "sort_order": "asc"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        names = [f["name"] for f in data["data"]]
        assert names == sorted(names), "Names should be sorted ascending"

    def test_sorting_desc(self, client):
        """Test descending sort"""
        response = client.get(
            "/fund/funds", params={"sort_by": "name", "sort_order": "desc"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        names = [f["name"] for f in data["data"]]
        assert names == sorted(names, reverse=True), "Names should be sorted descending"

    def test_feeder_filter_true(self, client):
        """Test filtering by is_feeder=true"""
        response = client.get("/fund/funds", params={"is_feeder": "true"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        # Verify all returned funds are feeder funds
        for fund in data["data"]:
            assert (
                fund.get("is_feeder") is True
            ), f"Expected feeder fund, got is_feeder={fund.get('is_feeder')}"

    def test_feeder_filter_false(self, client):
        """Test filtering by is_feeder=false"""
        response = client.get("/fund/funds", params={"is_feeder": "false"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        # Verify all returned funds are not feeder funds
        for fund in data["data"]:
            assert (
                fund.get("is_feeder") is False
            ), f"Expected non-feeder fund, got is_feeder={fund.get('is_feeder')}"

    def test_combined_filters_exchange(self, client):
        """Test combination of filters for exchange funds"""
        response = client.get(
            "/fund/funds",
            params={
                "fund_type": "场内",
                "index_names": "纳斯达克100",
                "page": 1,
                "limit": 10,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        for fund in data["data"]:
            assert fund["fund_type"] == "场内"

    def test_combined_filters_otc(self, client):
        """Test combination of filters for OTC funds"""
        response = client.get(
            "/fund/funds",
            params={
                "fund_type": "场外",
                "category": "A",
                "currency": "人民币",
                "index_names": "纳斯达克100",
                "page": 1,
                "limit": 10,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        for fund in data["data"]:
            assert fund["fund_type"] == "场外"
            assert fund.get("category") == "A"
            assert fund.get("currency") == "人民币"

    def test_response_structure(self, client):
        """Test that response has correct structure"""
        response = client.get("/fund/funds")
        assert response.status_code == 200
        data = response.json()

        assert "success" in data
        assert "data" in data
        assert "pagination" in data
        assert "stats" in data

        # Check pagination structure
        pagination = data["pagination"]
        assert "page" in pagination
        assert "limit" in pagination
        assert "total" in pagination
        assert "pages" in pagination

        # Check fund structure
        if data["data"]:
            fund = data["data"][0]
            assert "code" in fund
            assert "name" in fund
            assert "fund_type" in fund

    def test_empty_result(self, client):
        """Test that invalid filter combination returns empty result"""
        response = client.get(
            "/fund/funds", params={"index_names": "不存在的指数", "fund_type": "场内"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"] == [] or len(data["data"]) == 0
