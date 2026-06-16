"""
测试配置文件
用于配置pytest和coverage.py
"""

import pytest


def pytest_configure(config):
    """配置pytest"""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )


@pytest.fixture(scope="session")
def test_data_dir():
    """测试数据目录"""
    from pathlib import Path
    return Path(__file__).parent / "test_data"
