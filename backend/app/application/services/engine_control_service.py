from __future__ import annotations

from datetime import datetime, timezone

from app.core.errors import AppError


class EngineControlService:
    def __init__(self) -> None:
        now = datetime.now(timezone.utc)
        self._state = {
            "running": False,
            "ai_enabled": True,
            "kill_switch_active": False,
            "last_action": "initialized",
            "updated_at": now.isoformat(),
        }

    def status(self) -> dict:
        return dict(self._state)

    def start(self, actor_role: str) -> dict:
        if self._state["kill_switch_active"]:
            raise AppError("Kill switch is active. Reset kill switch before starting engine.", status_code=422)
        self._state["running"] = True
        self._touch("engine_started", actor_role)
        return self.status()

    def stop(self, actor_role: str) -> dict:
        self._state["running"] = False
        self._touch("engine_stopped", actor_role)
        return self.status()

    def refresh(self, actor_role: str) -> dict:
        self._touch("engine_refreshed", actor_role)
        return self.status()

    def kill_switch(self, actor_role: str) -> dict:
        self._state["running"] = False
        self._state["kill_switch_active"] = True
        self._touch("kill_switch_triggered", actor_role)
        return self.status()

    def ai_kill_switch(self, actor_role: str) -> dict:
        self._state["ai_enabled"] = False
        self._touch("ai_kill_switch_triggered", actor_role)
        return self.status()

    def reset_kill_switch(self, actor_role: str) -> dict:
        self._state["kill_switch_active"] = False
        self._state["ai_enabled"] = True
        self._touch("kill_switch_reset", actor_role)
        return self.status()

    def _touch(self, action: str, actor_role: str) -> None:
        self._state["last_action"] = f"{action}:{actor_role}"
        self._state["updated_at"] = datetime.now(timezone.utc).isoformat()
