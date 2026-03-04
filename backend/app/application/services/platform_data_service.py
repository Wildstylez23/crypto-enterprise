from __future__ import annotations

from datetime import datetime, timezone
from random import Random
from uuid import uuid4


class PlatformDataService:
    def __init__(self) -> None:
        self.wallets: list[dict] = []
        self.exchange_links: list[dict] = []
        self.alerts: list[dict] = []
        self.risk_limits = {
            "max_trade_notional": 50000.0,
            "max_open_trades": 15,
            "daily_loss_cap": 10000.0,
            "kill_switch_enabled": True,
        }

    # Wallets
    def create_demo_wallet(self, name: str, currency: str, start_capital: float) -> dict:
        wallet = {
            "id": str(uuid4()),
            "name": name,
            "currency": currency.upper(),
            "mode": "demo",
            "balance": start_capital,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        self.wallets.append(wallet)
        return wallet

    def connect_exchange_wallet(
        self,
        exchange: str,
        account_label: str,
        mode: str,
        api_key: str,
        api_secret: str,
        passphrase: str | None,
        required_for_green: bool,
    ) -> dict:
        link = {
            "id": str(uuid4()),
            "exchange": exchange.lower(),
            "account_label": account_label,
            "mode": mode.lower(),
            "required_for_green": required_for_green,
            "has_key": bool(api_key),
            "has_secret": bool(api_secret),
            "has_passphrase": bool(passphrase),
            "status": "connected" if api_key and api_secret else "incomplete",
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        self.exchange_links.append(link)
        return link

    def list_wallets(self) -> dict:
        return {
            "wallets": self.wallets,
            "exchange_links": self.exchange_links,
        }

    def update_wallet(self, wallet_id: str, name: str | None, currency: str | None) -> dict | None:
        for wallet in self.wallets:
            if wallet["id"] == wallet_id:
                if name:
                    wallet["name"] = name
                if currency:
                    wallet["currency"] = currency.upper()
                wallet["updated_at"] = datetime.now(timezone.utc).isoformat()
                return wallet
        return None

    def reset_wallet(self, wallet_id: str) -> dict | None:
        for wallet in self.wallets:
            if wallet["id"] == wallet_id and wallet["mode"] == "demo":
                wallet["balance"] = 0.0
                wallet["updated_at"] = datetime.now(timezone.utc).isoformat()
                return wallet
        return None

    def delete_wallet(self, wallet_id: str) -> bool:
        before = len(self.wallets)
        self.wallets = [wallet for wallet in self.wallets if wallet["id"] != wallet_id]
        return len(self.wallets) < before

    def reset_demo_wallets(self) -> dict:
        for wallet in self.wallets:
            if wallet["mode"] == "demo":
                wallet["balance"] = 0.0
                wallet["updated_at"] = datetime.now(timezone.utc).isoformat()
        return {"ok": True, "updated": len([w for w in self.wallets if w["mode"] == "demo"])}

    def positions(self, wallet_id: str | None = None) -> list[dict]:
        rng = Random(wallet_id or "default")
        sample = [
            {"symbol": "BTC/USDT", "side": "long", "size": round(rng.uniform(0.01, 0.5), 5), "pnl": round(rng.uniform(-120, 440), 2)},
            {"symbol": "ETH/USDT", "side": "long", "size": round(rng.uniform(0.1, 3), 5), "pnl": round(rng.uniform(-80, 360), 2)},
        ]
        return sample

    # Portfolio / risk / alerts / reports / admin
    def portfolio_value(self) -> dict:
        total = sum(float(wallet.get("balance", 0.0)) for wallet in self.wallets)
        if total == 0:
            total = 125000.0
        fx = 1.09
        return {
            "value_usd": round(total, 2),
            "value_eur": round(total / fx, 2),
            "fx_source": "ecb-synthetic",
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }

    def portfolio_fx(self) -> dict:
        return {
            "eur_to_usd": 1.09,
            "usd_to_eur": 0.9174,
            "source": "ecb-synthetic",
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }

    def portfolio_coverage(self) -> dict:
        return {
            "wallet_coverage_pct": 100.0,
            "position_coverage_pct": 87.5,
        }

    def portfolio_breakdown(self) -> list[dict]:
        now = datetime.now(timezone.utc).isoformat()
        return [
            {"type": "wallet", "source": "demo", "value_usd": 75000.0, "value_eur": 68807.34, "mark_price": 1.0, "updated_at": now},
            {"type": "position", "source": "binance", "value_usd": 50000.0, "value_eur": 45871.56, "mark_price": 1.0, "updated_at": now},
        ]

    def get_risk_limits(self) -> dict:
        return dict(self.risk_limits)

    def set_risk_limits(self, payload: dict) -> dict:
        self.risk_limits.update(payload)
        self.risk_limits["updated_at"] = datetime.now(timezone.utc).isoformat()
        return dict(self.risk_limits)

    def risk_exposure(self) -> dict:
        return {
            "by_asset": [{"asset": "BTC", "exposure_usd": 42000.0}, {"asset": "ETH", "exposure_usd": 28000.0}],
            "by_exchange": [{"exchange": "binance", "exposure_usd": 52000.0}],
            "var_1d_usd": 2800.0,
            "max_drawdown_pct": -8.4,
        }

    def create_alert(self, payload: dict) -> dict:
        item = {
            "id": str(uuid4()),
            "name": payload.get("name") or "Nieuwe alert",
            "status": payload.get("status") or "active",
            "severity": payload.get("severity") or "medium",
            "condition": payload.get("condition") or "",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        self.alerts.append(item)
        return item

    def list_alerts(self) -> list[dict]:
        return sorted(self.alerts, key=lambda row: row["created_at"], reverse=True)

    def update_alert(self, alert_id: str, payload: dict) -> dict | None:
        for alert in self.alerts:
            if alert["id"] == alert_id:
                alert.update(payload)
                alert["updated_at"] = datetime.now(timezone.utc).isoformat()
                return alert
        return None

    def delete_alert(self, alert_id: str) -> bool:
        before = len(self.alerts)
        self.alerts = [alert for alert in self.alerts if alert["id"] != alert_id]
        return len(self.alerts) < before

    def reports(self) -> list[dict]:
        return [
            {"id": "rpt-1", "name": "Dagelijks overzicht", "status": "ready", "generated_at": datetime.now(timezone.utc).isoformat()},
            {"id": "rpt-2", "name": "Risk rapport", "status": "ready", "generated_at": datetime.now(timezone.utc).isoformat()},
        ]

    def export_report(self, report_type: str, fmt: str) -> dict:
        return {
            "job_id": str(uuid4()),
            "report_type": report_type,
            "format": fmt,
            "status": "queued",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

    def admin_users(self) -> list[dict]:
        return [
            {"id": "u-1", "name": "Admin", "role": "admin"},
            {"id": "u-2", "name": "Trader", "role": "trader"},
        ]

    def admin_api_keys(self) -> list[dict]:
        return [{"id": "k-1", "label": "trading-bot", "status": "active"}]

    def admin_exchange_accounts(self) -> list[dict]:
        return self.exchange_links

    def admin_system_health(self) -> dict:
        return {
            "engine": "running",
            "risk": "active",
            "ai": "ready",
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }

    def admin_logs(self) -> list[dict]:
        return [
            {"level": "info", "message": "System initialized", "timestamp": datetime.now(timezone.utc).isoformat()},
        ]

    def chart_candles(self, symbol: str, limit: int = 200) -> list[dict]:
        rng = Random(symbol)
        now = datetime.now(timezone.utc)
        price = 50000.0 if "BTC" in symbol else 3000.0
        rows: list[dict] = []
        for idx in range(max(1, min(limit, 500))):
            drift = rng.uniform(-0.015, 0.015)
            open_price = price
            close_price = price * (1 + drift)
            high_price = max(open_price, close_price) * (1 + rng.uniform(0, 0.01))
            low_price = min(open_price, close_price) * (1 - rng.uniform(0, 0.01))
            volume = rng.uniform(50, 3000)
            rows.append(
                {
                    "ts": (now.timestamp() - (limit - idx) * 3600),
                    "open": round(open_price, 4),
                    "high": round(high_price, 4),
                    "low": round(low_price, 4),
                    "close": round(close_price, 4),
                    "volume": round(volume, 4),
                }
            )
            price = close_price
        return rows

    def chart_analysis(self) -> dict:
        return {
            "window": 80,
            "buy_threshold": 0.57,
            "sell_threshold": 0.42,
            "recommendation": "hold",
        }

    def chart_opportunities(self) -> list[dict]:
        return [
            {"symbol": "BTC/USDT", "type": "had_kans", "confidence": 0.74},
            {"symbol": "ETH/USDT", "type": "moeten_kans", "confidence": 0.68},
        ]

    def chart_recommended_settings(self) -> list[dict]:
        return [
            {"symbol": "BTC/USDT", "buy_threshold": 0.58, "sell_threshold": 0.43, "momentum_window": 34},
            {"symbol": "ETH/USDT", "buy_threshold": 0.56, "sell_threshold": 0.45, "momentum_window": 28},
        ]
