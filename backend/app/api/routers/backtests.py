from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import get_backtest_service
from app.application.services.backtest_service import BacktestService
from app.schemas.backtests import BacktestCreateRequest, BacktestRunResponse

router = APIRouter(prefix="/backtests", tags=["backtests"])


@router.post("", response_model=BacktestRunResponse, status_code=202)
async def create_backtest(
    payload: BacktestCreateRequest,
    service: BacktestService = Depends(get_backtest_service),
) -> BacktestRunResponse:
    run = await service.submit(payload)
    return BacktestRunResponse.model_validate(run, from_attributes=True)


@router.get("", response_model=list[BacktestRunResponse])
async def list_backtests(
    service: BacktestService = Depends(get_backtest_service),
) -> list[BacktestRunResponse]:
    runs = await service.list_runs()
    return [BacktestRunResponse.model_validate(run, from_attributes=True) for run in runs]


@router.get("/{run_id}", response_model=BacktestRunResponse)
async def get_backtest(
    run_id: str,
    service: BacktestService = Depends(get_backtest_service),
) -> BacktestRunResponse:
    run = await service.get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Backtest run not found.")
    return BacktestRunResponse.model_validate(run, from_attributes=True)
