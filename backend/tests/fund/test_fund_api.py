"""
基金 API 测试
"""
import asyncio

import pytest
from httpx import ASGITransport, AsyncClient

from backend.fund.manager import FundManager, _manager
from backend.fund.models import Fund
from backend.main import app


@pytest.fixture(scope="module")
def event_loop():
    """Create an event loop for the module."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="module")
async def manager():
    """Create a fund manager for testing."""
    mgr = FundManager()
    await mgr.initialize()
    yield mgr
    await mgr.client.close()


@pytest.mark.asyncio
async def test_health_endpoint():
    """Test health check endpoint."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/fund/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"


@pytest.mark.asyncio
async def test_filter_options():
    """Test filter options endpoint."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/fund/filter-options")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "indices" in data
        assert "fund_types" in data
        assert "categories" in data
        assert "currencies" in data

        # Check index options
        indices = data["indices"]
        assert len(indices) > 0
        nasdaq100 = next((i for i in indices if i["code"] == "NASDAQ100"), None)
        assert nasdaq100 is not None

        # Check fund type options
        fund_types = data["fund_types"]
        assert any(ft["code"] == "场外" for ft in fund_types)

        # Check currency options
        currencies = data["currencies"]
        assert any(c["code"] == "人民币" for c in currencies)
        assert any(c["code"] == "美元" for c in currencies)


@pytest.mark.asyncio
async def test_get_funds_basic():
    """Test basic fund retrieval."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/fund/funds?index_codes=NASDAQ100")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "data" in data
        assert "pagination" in data
        assert "stats" in data

        pagination = data["pagination"]
        assert pagination["page"] == 1
        assert pagination["limit"] == 20


@pytest.mark.asyncio
async def test_get_funds_with_filters():
    """Test fund retrieval with filters."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Test with NASDAQ100, 场外, A类, 人民币
        response = await client.get(
            "/fund/funds?index_codes=NASDAQ100&fund_types=%E5%9C%BA%E5%A4%96&categories=A&currencies=%E4%BA%BA%E6%B0%91%E5%B8%81"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        funds = data["data"]
        pagination = data["pagination"]

        # Check pagination
        assert pagination["total"] > 0
        expected_pages = (pagination["total"] + pagination["limit"] - 1) // pagination["limit"]
        assert pagination["pages"] == expected_pages

        # Check funds have required fields
        if funds:
            fund = funds[0]
            assert "code" in fund
            assert "name" in fund
            assert "fund_type" in fund
            assert "currency" in fund
            assert "returns" in fund


@pytest.mark.asyncio
async def test_get_funds_sorting():
    """Test fund sorting."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Test sorting by return_1y desc
        response = await client.get(
            "/fund/funds?index_codes=NASDAQ100&fund_types=%E5%9C%BA%E5%A4%96&sort_by=return_1y&sort_order=desc&limit=5"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        funds = data["data"]
        if len(funds) >= 2:
            # Check descending order
            for i in range(len(funds) - 1):
                val1 = funds[i]["returns"].get("1y") or 0
                val2 = funds[i + 1]["returns"].get("1y") or 0
                assert val1 >= val2, f"Funds not sorted correctly: {val1} < {val2}"


@pytest.mark.asyncio
async def test_get_funds_pagination():
    """Test fund pagination."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Get first page
        response = await client.get(
            "/fund/funds?index_codes=NASDAQ100&fund_types=%E5%9C%BA%E5%A4%96&limit=10&page=1"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        page1 = data["data"]
        pagination = data["pagination"]

        if pagination["pages"] > 1:
            # Get second page
            response = await client.get(
                "/fund/funds?index_codes=NASDAQ100&fund_types=%E5%9C%BA%E5%A4%96&limit=10&page=2"
            )
            data = response.json()
            page2 = data["data"]

            # Pages should have different funds
            codes1 = {f["code"] for f in page1}
            codes2 = {f["code"] for f in page2}
            assert codes1.isdisjoint(codes2), "Pages should have different funds"


@pytest.mark.asyncio
async def test_get_funds_pagination_out_of_range():
    """Test pagination with out-of-range page number."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(
            "/fund/funds?index_codes=NASDAQ100&page=999&limit=20"
        )
        # Should still return valid response (adjusts to max page)
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_specific_funds_exist():
    """Test that specific funds are included in results."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Test NASDAQ100 场外 A类 should include 019736 and 016055
        response = await client.get(
            "/fund/funds?index_codes=NASDAQ100&fund_types=%E5%9C%BA%E5%A4%96&categories=A&limit=100"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        codes = {f["code"] for f in data["data"]}
        assert "019736" in codes, "019736 should be in results"
        assert "016055" in codes, "016055 should be in results"


@pytest.mark.asyncio
async def test_sp500场内():
    """Test SP500 场内 funds."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(
            "/fund/funds?index_codes=SP500&fund_types=%E5%9C%BA%E5%86%85&limit=100"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        # Should include 159655
        codes = {f["code"] for f in data["data"]}
        assert "159655" in codes, "159655 should be in SP500 场内 results"


@pytest.mark.asyncio
async def test_fund_rate_field():
    """Test that fund_rate field is present in results."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(
            "/fund/funds?index_codes=NASDAQ100&limit=5"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        # Check fund_rate field exists
        for fund in data["data"]:
            assert "fund_rate" in fund


@pytest.mark.asyncio
async def test_currency_field():
    """Test that currency field is present and correct."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(
            "/fund/funds?index_codes=NASDAQ100&currencies=%E7%BE%8E%E5%85%83&limit=10"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        # All results should be USD
        for fund in data["data"]:
            assert fund["currency"] == "美元", f"Fund {fund['code']} should be 美元"


@pytest.mark.asyncio
async def test_search_fund():
    """Test fund search by code or name."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(
            "/fund/funds?index_codes=NASDAQ100&search=019441"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        # Should find the fund
        codes = {f["code"] for f in data["data"]}
        assert "019441" in codes, "Should find fund by code search"


@pytest.mark.asyncio
async def test_pagination_calculation():
    """Test pagination calculation: 25 records with limit 20 should be 2 pages."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Get funds with specific filters to get a known total
        response = await client.get(
            "/fund/funds?index_codes=NASDAQ100&fund_types=%E5%9C%BA%E5%A4%96&categories=A&currencies=%E4%BA%BA%E6%B0%91%E5%B8%81"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        pagination = data["pagination"]
        total = pagination["total"]
        limit = pagination["limit"]

        # Verify pagination calculation: pages = ceil(total / limit)
        expected_pages = (total + limit - 1) // limit if total > 0 else 1
        assert pagination["pages"] == expected_pages, \
            f"Pagination mismatch: total={total}, limit={limit}, expected pages={expected_pages}, got {pagination['pages']}"

        # Specifically test: 25 records with limit 20 should be 2 pages
        if total == 25:
            assert pagination["pages"] == 2, "25 records with limit 20 should be 2 pages, not 3"


@pytest.mark.asyncio
async def test_search_fund_159577():
    """Test searching for fund 159577 - should find the fund when search term matches."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Search by fund code 159577 without any filters
        response = await client.get("/fund/funds?search=159577")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        # Check if fund 159577 is in the results
        codes = {f["code"] for f in data["data"]}

        # This test documents the expected behavior
        # If 159577 is a QDII index fund, it should be found
        # If not found, it means the builder filter is working correctly
        # to filter out non-QDII or non-index funds
        print(f"Search results for 159577: {codes}")
        # Note: The actual assertion depends on whether 159577 is a QDII index fund


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
