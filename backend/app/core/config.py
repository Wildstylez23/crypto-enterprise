from __future__ import annotations

import json
from functools import lru_cache
from typing import Any, List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(default="CryptoEngine V1")
    app_env: str = Field(default="development")
    api_v1_prefix: str = Field(default="/api/v1")
    log_level: str = Field(default="INFO")
    cors_origins: str = Field(default="http://localhost:4200")

    postgres_dsn: str = Field(default="postgresql+asyncpg://cryptoengine:cryptoengine@localhost:5432/cryptoengine")
    redis_dsn: str = Field(default="redis://localhost:6379/0")
    jwt_secret: str = Field(default="change-me")

    dev_auto_create_tables: bool = Field(default=True)
    optional_infra_on_startup: bool = Field(default=True)
    demo_mode: bool = Field(default=True)

    freqtrade_cmd: str = Field(default="freqtrade")
    freqtrade_config_path: str = Field(default="/workspace/freqtrade/user_data/config.json")
    freqtrade_strategy_path: str = Field(default="/workspace/freqtrade/user_data/strategies")
    allow_fake_backtests: bool = Field(default=True)

    tradingview_webhook_secret: str = Field(default="replace-me")
    default_quote_asset: str = Field(default="USDT")
    max_order_notional: float = Field(default=50_000.0)
    daily_loss_cap: float = Field(default=10_000.0)
    restricted_symbols: str = Field(default="XMR/USDT")
    live_execution_enabled: bool = Field(default=False)
    in_api_bot_worker_enabled: bool = Field(default=True)
    bot_worker_poll_ms: int = Field(default=1000)
    redis_signal_stream_key: str = Field(default="signals_stream")
    redis_signal_group: str = Field(default="bot_workers")
    exchange_credentials_json: str = Field(default="{}")
    allow_live_market_fetch: bool = Field(default=False)
    market_watchlist: str = Field(
        default="BTC/USDT,ETH/USDT,SOL/USDT,ADA/USDT,LINK/USDT,AVAX/USDT,XRP/USDT,DOT/USDT"
    )
    news_rss_urls: str = Field(
        default="https://www.coindesk.com/arc/outboundfeeds/rss/,https://cointelegraph.com/rss"
    )

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origins_list(self) -> List[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]

    @property
    def restricted_symbols_list(self) -> List[str]:
        return [item.strip().upper() for item in self.restricted_symbols.split(",") if item.strip()]

    @property
    def exchange_credentials(self) -> dict[str, dict[str, Any]]:
        try:
            parsed = json.loads(self.exchange_credentials_json)
        except json.JSONDecodeError:
            return {}
        if not isinstance(parsed, dict):
            return {}
        credentials: dict[str, dict[str, Any]] = {}
        for key, value in parsed.items():
            if isinstance(key, str) and isinstance(value, dict):
                credentials[key.lower()] = value
        return credentials

    @property
    def market_watchlist_list(self) -> List[str]:
        return [item.strip().upper() for item in self.market_watchlist.split(",") if item.strip()]

    @property
    def news_rss_urls_list(self) -> List[str]:
        return [item.strip() for item in self.news_rss_urls.split(",") if item.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
