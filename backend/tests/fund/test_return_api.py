"""
Test cases for fund period return API endpoints
"""

from datetime import datetime, timedelta

import pytest


class TestPeriodReturn:
    """Test cases for GET /fund/period-return/{fund_code} endpoint"""

    def test_period_return_valid(self, client):
        """Test calculating period return for a valid fund"""
        # First get a fund code
        funds_response = client.get("/fund/funds", params={"limit": 1})
        assert funds_response.status_code == 200
        funds_data = funds_response.json()

        if not funds_data["data"]:
            pytest.skip("No funds available for testing")

        fund_code = funds_data["data"][0]["code"]

        # Calculate period return for last 30 days
        end_date = datetime.now().strftime("%Y-%m-%d")
        start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

        response = client.get(
            f"/fund/period-return/{fund_code}",
            params={"start_date": start_date, "end_date": end_date},
        )
        assert response.status_code == 200
        response.json()
        # Response should have fund_code and either success=True with return_rate or an error

    def test_period_return_invalid_fund(self, client):
        """Test period return for invalid fund code"""
        response = client.get(
            "/fund/period-return/999999",
            params={"start_date": "2024-01-01", "end_date": "2024-12-31"},
        )
        # Should return 200 with success=False or 404/500
        assert response.status_code in [200, 404, 500]


class TestBatchPeriodReturn:
    """Test cases for GET /fund/period-return-batch endpoint"""

    def test_batch_period_return(self, client):
        """Test batch calculating period return"""
        # First get some fund codes
        funds_response = client.get("/fund/funds", params={"limit": 3})
        assert funds_response.status_code == 200
        funds_data = funds_response.json()

        if len(funds_data["data"]) < 2:
            pytest.skip("Not enough funds available for testing")

        fund_codes = [f["code"] for f in funds_data["data"][:3]]

        # Calculate period return for last 30 days
        end_date = datetime.now().strftime("%Y-%m-%d")
        start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

        response = client.get(
            "/fund/period-return-batch",
            params={
                "fund_codes": ",".join(fund_codes),
                "start_date": start_date,
                "end_date": end_date,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "data" in data

    def test_batch_period_return_empty_codes(self, client):
        """Test batch period return with empty codes"""
        response = client.get(
            "/fund/period-return-batch",
            params={
                "fund_codes": "",
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
            },
        )
        # Should return 400 or 500 for empty codes
        assert response.status_code in [400, 500]


class TestYearReturn:
    """Test cases for GET /fund/year-return/{fund_code} endpoint"""

    def test_year_return(self, client):
        """Test getting year return for a fund"""
        # First get a fund code
        funds_response = client.get("/fund/funds", params={"limit": 1})
        assert funds_response.status_code == 200
        funds_data = funds_response.json()

        if not funds_data["data"]:
            pytest.skip("No funds available for testing")

        fund_code = funds_data["data"][0]["code"]

        response = client.get(f"/fund/year-return/{fund_code}", params={"year": 2024})
        assert response.status_code == 200
        data = response.json()
        assert "year" in data


class TestGuotaiNasdaqYearReturn:
    """
    国泰纳斯达克100指数(160213)年收益率测试
    确保分红再投资收益率计算正确，与官网一致
    """

    FUND_CODE = "160213"

    # 官网数据（作为参照标准）
    EXPECTED_RETURNS = {
        2020: 36.97,
        2021: 22.99,
        2022: -28.14,
        2023: 56.33,
        2024: 25.86,
        2025: 16.11,
    }

    # 允许的误差范围
    TOLERANCE = 0.1

    def test_2020_return(self, client):
        """测试2020年收益率 - 有分红"""
        response = client.get(
            f"/fund/year-return/{self.FUND_CODE}", params={"year": 2020}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert (
            abs(data["display_return_rate"] - self.EXPECTED_RETURNS[2020])
            < self.TOLERANCE
        )

    def test_2021_return(self, client):
        """测试2021年收益率 - 无分红"""
        response = client.get(
            f"/fund/year-return/{self.FUND_CODE}", params={"year": 2021}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert (
            abs(data["display_return_rate"] - self.EXPECTED_RETURNS[2021])
            < self.TOLERANCE
        )

    def test_2022_return(self, client):
        """测试2022年收益率 - 负收益"""
        response = client.get(
            f"/fund/year-return/{self.FUND_CODE}", params={"year": 2022}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert (
            abs(data["display_return_rate"] - self.EXPECTED_RETURNS[2022])
            < self.TOLERANCE
        )

    def test_2023_return(self, client):
        """测试2023年收益率"""
        response = client.get(
            f"/fund/year-return/{self.FUND_CODE}", params={"year": 2023}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert (
            abs(data["display_return_rate"] - self.EXPECTED_RETURNS[2023])
            < self.TOLERANCE
        )

    def test_2024_return(self, client):
        """测试2024年收益率"""
        response = client.get(
            f"/fund/year-return/{self.FUND_CODE}", params={"year": 2024}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert (
            abs(data["display_return_rate"] - self.EXPECTED_RETURNS[2024])
            < self.TOLERANCE
        )

    def test_2025_return(self, client):
        """测试2025年收益率 - 有分红"""
        response = client.get(
            f"/fund/year-return/{self.FUND_CODE}", params={"year": 2025}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert (
            abs(data["display_return_rate"] - self.EXPECTED_RETURNS[2025])
            < self.TOLERANCE
        )

    def test_all_years_consistency(self, client):
        """测试所有年份的收益率一致性"""
        for year, expected in self.EXPECTED_RETURNS.items():
            response = client.get(
                f"/fund/year-return/{self.FUND_CODE}", params={"year": year}
            )
            assert response.status_code == 200, f"Year {year} request failed"
            data = response.json()
            assert data["success"] is True, f"Year {year} calculation failed"
            actual = data["display_return_rate"]
            assert (
                abs(actual - expected) < self.TOLERANCE
            ), f"Year {year}: expected {expected}%, got {actual}%"


class TestMonthReturn:
    """Test cases for GET /fund/month-return/{fund_code} endpoint"""

    def test_month_return(self, client):
        """Test getting month return for a fund"""
        # First get a fund code
        funds_response = client.get("/fund/funds", params={"limit": 1})
        assert funds_response.status_code == 200
        funds_data = funds_response.json()

        if not funds_data["data"]:
            pytest.skip("No funds available for testing")

        fund_code = funds_data["data"][0]["code"]

        response = client.get(
            f"/fund/month-return/{fund_code}", params={"year": 2024, "month": 6}
        )
        assert response.status_code == 200
        data = response.json()
        assert "year" in data
        assert "month" in data

    def test_month_return_invalid_month(self, client):
        """Test month return with invalid month"""
        funds_response = client.get("/fund/funds", params={"limit": 1})
        if not funds_response.json().get("data"):
            pytest.skip("No funds available for testing")

        fund_code = funds_response.json()["data"][0]["code"]

        response = client.get(
            f"/fund/month-return/{fund_code}",
            params={"year": 2024, "month": 13},  # Invalid month
        )
        # Should return 422 for validation error
        assert response.status_code == 422
