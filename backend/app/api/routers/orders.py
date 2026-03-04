from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_order_service
from app.application.services.order_service import OrderService
from app.core.errors import AppError
from app.schemas.orders import OrderCancelResponse, OrderCreateRequest, OrderResponse

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=OrderResponse, status_code=202)
async def create_order(
    payload: OrderCreateRequest,
    service: OrderService = Depends(get_order_service),
) -> OrderResponse:
    order = await service.create_order(payload=payload)
    return OrderResponse.model_validate(order, from_attributes=True)


@router.get("", response_model=list[OrderResponse])
async def list_orders(service: OrderService = Depends(get_order_service)) -> list[OrderResponse]:
    orders = await service.list_orders()
    return [OrderResponse.model_validate(order, from_attributes=True) for order in orders]


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(order_id: str, service: OrderService = Depends(get_order_service)) -> OrderResponse:
    order = await service.get_order(order_id)
    if order is None:
        raise AppError("Order not found.", status_code=404)
    return OrderResponse.model_validate(order, from_attributes=True)


@router.post("/{order_id}/cancel", response_model=OrderCancelResponse)
async def cancel_order(order_id: str, service: OrderService = Depends(get_order_service)) -> OrderCancelResponse:
    order = await service.cancel_order(order_id)
    return OrderCancelResponse(id=order.id, status=order.status)
