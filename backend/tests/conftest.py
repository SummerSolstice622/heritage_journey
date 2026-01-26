"""
Pytest configuration for heritage tests
"""
import pytest
import sys
import os
import asyncio

# Set the correct database path BEFORE importing any heritage modules
# This must be done before any heritage imports
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ['DB_PATH'] = os.path.join(project_root, 'life_track.db')

# Add backend to path - need to add parent directory for 'heritage' module
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Initialize the heritage container synchronously at module load time
# This is critical for tests to work with xdist workers
import heritage.container as container_module
_loop = asyncio.new_event_loop()
asyncio.set_event_loop(_loop)
awaitable = container_module.container.initialize()
_loop.run_until_complete(awaitable)

from fastapi.testclient import TestClient


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    # Use the same import path as the router to ensure we get the same container instance
    from backend.heritage.container import container as cm

    if not hasattr(cm, 'heritage_manager') or cm._initialized is False:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(cm.initialize())

    import backend.main as main_module
    return TestClient(main_module.app)

