"""
Pytest configuration for heritage tests
"""

import asyncio
import os
import sys

import pytest

# Set the correct database path BEFORE importing any heritage modules
# This must be done before any heritage imports
project_root = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
os.environ["DB_PATH"] = os.path.join(project_root, "life_track.db")

# Add backend to path - need to add parent directory for 'heritage' module
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Initialize the heritage container synchronously at module load time
# This is critical for tests to work with xdist workers
import heritage.container as container_module  # noqa: E402

_loop = asyncio.new_event_loop()
asyncio.set_event_loop(_loop)
awaitable = container_module.container.initialize()
_loop.run_until_complete(awaitable)

from fastapi.testclient import TestClient  # noqa: E402

import backend.main as main_module  # noqa: E402


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(main_module.app)
