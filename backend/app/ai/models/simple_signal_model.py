from __future__ import annotations

import torch
from torch import nn


class SimpleSignalModel(nn.Module):
    def __init__(self, input_size: int = 8) -> None:
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(input_size, 16),
            nn.ReLU(),
            nn.Linear(16, 1),
            nn.Tanh(),
        )

    def forward(self, tensor: torch.Tensor) -> torch.Tensor:  # pragma: no cover - thin wrapper
        return self.network(tensor)
