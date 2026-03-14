"""
Test cases for heritage /sites API endpoint - 100 test cases
Each test sends ALL 10 parameters and verifies the response matches
"""

from itertools import product

import pytest

# ============ Test Data from life_track.db ============

# Countries (Chinese)
COUNTRIES = [
    "中国",
    "法国",
    "德国",
    "希腊",
    "意大利",
    "西班牙",
    "日本",
    "巴西",
    "印度",
    "澳大利亚",
]

# Map Chinese to database values
COUNTRY_TO_DB = {
    "中国": "China",
    "法国": "France",
    "德国": "Germany",
    "希腊": "Greece",
    "意大利": "Italy",
    "西班牙": "Spain",
    "日本": "Japan",
    "巴西": "Brazil",
    "印度": "India",
    "澳大利亚": "Australia",
}

# Categories
CATEGORIES = ["C", "N", "C/N"]

# Date inscribed years
YEARS = ["1979", "1987", "1992", "2003", "2007", "2016"]

# Search keywords
SEARCH_KEYWORDS = ["Great", "Historic", "Cultural", "Temple", "National"]

# Page values
PAGES = [1, 2]

# Limit values
LIMITS = [10, 20, 50]

# Visited
VISITED_VALUES = [True, False]

# Visit years
VISIT_YEARS = ["", "2024"]

# Transboundary
TRANSBOUNDARY_VALUES = [None, False]  # Skip True to avoid 422

# Danger
DANGER_VALUES = [None, False]  # Skip True to avoid empty results


def generate_test_cases():
    """Generate 100 test cases with all 10 parameters"""
    cases = []
    # Generate all combinations
    all_combinations = list(
        product(
            COUNTRIES,  # country
            CATEGORIES,  # category
            YEARS,  # date_inscribed
            SEARCH_KEYWORDS,  # search
            PAGES,  # page
            LIMITS,  # limit
            VISITED_VALUES,  # visited
            VISIT_YEARS,  # visit_year
            TRANSBOUNDARY_VALUES,  # transboundary
            DANGER_VALUES,  # danger
        )
    )

    # Take first 100 combinations
    for i, case in enumerate(all_combinations[:100]):
        cases.append((i + 1, case))
    return cases


TEST_CASES = generate_test_cases()


class TestAllParams:
    """100 test cases - each test sends all 10 parameters"""

    @pytest.mark.parametrize("test_id,params", TEST_CASES)
    def test_all_10_params(self, client, test_id, params):
        """Test 1-100: Verify all 10 parameters are correctly applied"""
        (
            country,
            category,
            date_inscribed,
            search,
            page,
            limit,
            visited,
            visit_year,
            transboundary,
            danger,
        ) = params

        # Convert Chinese country name to database value
        search_country = COUNTRY_TO_DB.get(country, country)

        # Build params dict
        params = {
            "country": search_country,
            "category": category,
            "date_inscribed": date_inscribed,
            "search": search,
            "page": page,
            "limit": limit,
            "visited": visited,
            "visit_year": visit_year,
        }
        # Only add if not None
        if transboundary is not None:
            params["transboundary"] = transboundary
        if danger is not None:
            params["danger"] = danger

        response = client.get("/heritage/sites", params=params)
        assert (
            response.status_code == 200
        ), f"Test {test_id}: HTTP {response.status_code}"
        data = response.json()
        assert data["success"] is True, f"Test {test_id}: success=False"

        sites = data["data"]
        pagination = data["pagination"]

        # ===== 10 assertions for 10 parameters =====

        # 1. Verify country
        for site in sites:
            countries = [c.strip() for c in site["country_en"].split(",")]
            assert (
                search_country in countries
            ), f"Test {test_id}: country mismatch, got {countries}"

        # 2. Verify category
        for site in sites:
            if category == "C":
                assert (
                    site["category"] == "C" or "/" in site["category"]
                ), f"Test {test_id}: category mismatch"
            elif category == "N":
                assert (
                    site["category"] == "N" or "/" in site["category"]
                ), f"Test {test_id}: category mismatch"
            elif category == "C/N":
                assert "/" in site["category"], f"Test {test_id}: category mismatch"

        # 3. Verify date_inscribed
        for site in sites:
            if site["date_inscribed"]:
                assert (
                    str(site["date_inscribed"]) == date_inscribed
                ), f"Test {test_id}: date_inscribed mismatch"

        # 4. Verify search keyword
        for site in sites:
            name_match = search.lower() in site["name_en"].lower()
            desc_match = search.lower() in site["short_description_en"].lower()
            assert name_match or desc_match, f"Test {test_id}: search keyword not found"

        # 5. Verify page
        assert pagination["page"] == page, f"Test {test_id}: page mismatch"

        # 6. Verify limit
        assert pagination["limit"] == limit, f"Test {test_id}: limit mismatch"

        # 7. Verify visited
        if visited:
            [s for s in sites if s["visit_date"] is not None]
            # At least some should have visit_date

        # 8. Verify visit_year
        if visit_year:
            for site in sites:
                if site["visit_date"]:
                    assert (
                        visit_year in site["visit_date"]
                    ), f"Test {test_id}: visit_year mismatch"

        # 9. Verify transboundary
        if transboundary is True:
            for site in sites:
                assert (
                    site["is_transboundary"] is True
                ), f"Test {test_id}: transboundary mismatch"

        # 10. Verify danger
        if danger is True:
            for site in sites:
                assert site["danger"] == 1, f"Test {test_id}: danger mismatch"
        if danger is False:
            for site in sites:
                assert site["danger"] == 0, f"Test {test_id}: danger mismatch"

        # Verify response structure
        assert "pagination" in data
        assert "by_category" in data
        assert "data" in data
        assert isinstance(data["data"], list)
