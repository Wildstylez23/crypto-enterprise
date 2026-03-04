from __future__ import annotations

import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter(tags=["ws"])


@router.websocket("/ws/trades")
async def trades_socket(websocket: WebSocket) -> None:
    manager = websocket.app.state.ws_manager
    await manager.connect("trades", websocket)
    try:
        while True:
            await websocket.send_json({"channel": "trades", "type": "heartbeat"})
            await asyncio.sleep(15)
    except WebSocketDisconnect:
        manager.disconnect("trades", websocket)


@router.websocket("/ws/backtests")
async def backtests_socket(websocket: WebSocket) -> None:
    manager = websocket.app.state.ws_manager
    await manager.connect("backtests", websocket)
    try:
        while True:
            await websocket.send_json({"channel": "backtests", "type": "heartbeat"})
            await asyncio.sleep(15)
    except WebSocketDisconnect:
        manager.disconnect("backtests", websocket)


@router.websocket("/ws/orders")
async def orders_socket(websocket: WebSocket) -> None:
    manager = websocket.app.state.ws_manager
    await manager.connect("orders", websocket)
    try:
        while True:
            await websocket.send_json({"channel": "orders", "type": "heartbeat"})
            await asyncio.sleep(15)
    except WebSocketDisconnect:
        manager.disconnect("orders", websocket)


@router.websocket("/ws/bots")
async def bots_socket(websocket: WebSocket) -> None:
    manager = websocket.app.state.ws_manager
    await manager.connect("bots", websocket)
    try:
        while True:
            await websocket.send_json({"channel": "bots", "type": "heartbeat"})
            await asyncio.sleep(15)
    except WebSocketDisconnect:
        manager.disconnect("bots", websocket)


@router.websocket("/ws/signals")
async def signals_socket(websocket: WebSocket) -> None:
    manager = websocket.app.state.ws_manager
    await manager.connect("signals", websocket)
    try:
        while True:
            await websocket.send_json({"channel": "signals", "type": "heartbeat"})
            await asyncio.sleep(15)
    except WebSocketDisconnect:
        manager.disconnect("signals", websocket)


@router.websocket("/ws/markets")
async def markets_socket(websocket: WebSocket) -> None:
    manager = websocket.app.state.ws_manager
    await manager.connect("markets", websocket)
    try:
        while True:
            await websocket.send_json({"channel": "markets", "type": "heartbeat"})
            await asyncio.sleep(15)
    except WebSocketDisconnect:
        manager.disconnect("markets", websocket)
