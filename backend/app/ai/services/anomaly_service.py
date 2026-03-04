from __future__ import annotations

from statistics import mean, pstdev


class RiskAnomalyService:
    def evaluate(self, values: list[float]) -> dict[str, float | bool]:
        if len(values) < 2:
            return {"anomaly": False, "z_score": 0.0}
        baseline = mean(values[:-1])
        sigma = pstdev(values[:-1]) or 1.0
        z_score = (values[-1] - baseline) / sigma
        return {"anomaly": abs(z_score) >= 2.5, "z_score": round(z_score, 3)}
