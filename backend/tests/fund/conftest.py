"""
Pytest configuration for fund tests
"""

import os
import sys

import pytest

# Add backend to path
project_root = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
sys.path.insert(0, project_root)

from fastapi.testclient import TestClient  # noqa: E402


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    import backend.main as main_module

    return TestClient(main_module.app)
