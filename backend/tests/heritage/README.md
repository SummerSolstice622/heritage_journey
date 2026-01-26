# Heritage Sites API Tests

This directory contains test cases for the heritage `/sites` API endpoint.

## Test Structure

- `test_sites_api.py` - Main test file with ~100 test cases

## Test Categories

1. **TestGetSitesBasic** - Basic functionality tests (10 countries × 10 assertions = 100 assertions)
2. **TestGetSitesCategory** - Category filtering tests (4 categories × 10 assertions = 40 assertions)
3. **TestGetSitesDateInscribed** - Year filtering tests (7 years × 10 assertions = 70 assertions)
4. **TestGetSitesSearch** - Search functionality tests (6 keywords × 10 assertions = 60 assertions)
5. **TestGetSitesPagination** - Pagination tests (4 combinations × 10 assertions = 40 assertions)
6. **TestGetSitesVisited** - Visited status filtering (2 values × 10 assertions = 20 assertions)
7. **TestGetSitesTransboundary** - Transboundary filtering (3 values × 10 assertions = 30 assertions)
8. **TestGetSitesDanger** - Danger status filtering (3 values × 10 assertions = 30 assertions)
9. **TestGetSitesCombinedFilters** - Combined filter tests (5 combinations × 10 assertions = 50 assertions)
10. **TestGetSitesEdgeCases** - Edge case tests (10 tests × 10 assertions = 100 assertions)
11. **TestGetSitesResponseStructure** - Response structure validation (10 assertions)

Total: ~110 test cases with ~1100 assertions

## Running Tests

### Run all heritage site tests
```bash
cd backend
pytest tests/heritage/test_sites_api.py -v
```

### Run with parallel execution (10 workers)
```bash
cd backend
pytest tests/heritage/test_sites_api.py -n 10 -v
```

### Run specific test class
```bash
pytest tests/heritage/test_sites_api.py::TestGetSitesBasic -v
```

### Run specific test
```bash
pytest tests/heritage/test_sites_api.py::TestGetSitesBasic::test_filter_by_country -v
```

### Run with pytest.ini configuration
```bash
cd backend
pytest
```

The `pytest.ini` file configures:
- Parallel execution with 10 workers (`-n 10`)
- Short traceback output (`--tb=short`)
- Correct test paths and naming conventions

## Test Data

Tests use real data from `life_track.db` database:
- Countries: Afghanistan, Albania, Algeria, Argentina, Australia, Austria, etc.
- Categories: C (Cultural), N (Natural), M (Mixed)
- Years: 1979-2016
- Search keywords: Great, Historic, Cultural, National, Park, Temple

## Assertions

Each test verifies:
1. Response success status
2. Data format and structure
3. Filter matching (sites match requested parameters)
4. Pagination validity
5. Field presence and types
6. Field value ranges and constraints
7. Unique identifiers
8. Coordinate validity
9. Category structure
10. Response completeness
