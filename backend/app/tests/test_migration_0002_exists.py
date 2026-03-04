from pathlib import Path


def test_trading_execution_migration_exists() -> None:
    migration = Path(__file__).resolve().parents[2] / 'alembic' / 'versions' / '0002_trading_execution_core.py'
    assert migration.exists()
