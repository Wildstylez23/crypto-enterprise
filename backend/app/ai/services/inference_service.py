from __future__ import annotations

try:
    import torch
except ModuleNotFoundError:  # pragma: no cover - environment-dependent fallback
    torch = None


class InferenceService:
    def __init__(self, input_size: int = 8) -> None:
        self.input_size = input_size
        self.model = None
        if torch is not None:
            from app.ai.models.simple_signal_model import SimpleSignalModel

            self.model = SimpleSignalModel(input_size=input_size)
            self.model.eval()

    def score(self, symbol: str, features: list[float]) -> dict[str, float | str]:
        vector = features[: self.input_size] + [0.0] * max(0, self.input_size - len(features))
        if self.model is not None and torch is not None:
            tensor = torch.tensor(vector[: self.input_size], dtype=torch.float32).reshape(1, -1)
            with torch.no_grad():
                raw_score = float(self.model(tensor).squeeze().item())
        else:
            baseline = sum(vector[: self.input_size]) / max(1, self.input_size)
            raw_score = max(-1.0, min(1.0, baseline))

        confidence = min(0.99, abs(raw_score) + 0.5)
        direction = "buy" if raw_score >= 0 else "sell"
        return {
            "symbol": symbol,
            "score": raw_score,
            "direction": direction,
            "confidence": confidence,
        }
