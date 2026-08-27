"""
Pytest Test Fixtures and Configurations
"""

import pytest
from app import create_app
from app.config import TestingConfig


@pytest.fixture
def app():
    """Creates a test Flask application."""
    test_app = create_app(TestingConfig)
    yield test_app


@pytest.fixture
def client(app):
    """Provides a test client for simulating HTTP requests."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Provides a test CLI runner."""
    return app.test_cli_runner()
