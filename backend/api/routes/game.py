from fastapi import APIRouter, HTTPException

from api.schemas.game import (
    ExchangeRequest,
    GameResponse,
    to_game_response,
)
from services.game_service import GameService


router = APIRouter(
    prefix="/games",
    tags=["Games"],
)

game_service = GameService()

import traceback

@router.post("", response_model=GameResponse, status_code=201)
async def create_game():
    try:
        session = await game_service.create_session()
        return to_game_response(session)

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=str(e),
        )

@router.get("/{game_id}", response_model=GameResponse)
async def get_game(game_id: str):
    try:
        session = game_service._get_session(game_id)
        return to_game_response(session)

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e),
        )

@router.post("/{game_id}/draft/start", response_model=GameResponse)
async def start_draft(game_id: str):
    try:
        session = await game_service.start_draft(game_id)
        return to_game_response(session)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

@router.post("/{game_id}/draft/take", response_model=GameResponse)
async def take_offer(game_id: str):
    try:
        session = await game_service.take_offer(game_id)
        return to_game_response(session)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

@router.post("/{game_id}/draft/skip", response_model=GameResponse)
async def skip_offer(game_id: str):
    try:
        session = await game_service.skip_offer(game_id)
        return to_game_response(session)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

@router.post("/{game_id}/exchange/start", response_model=GameResponse)
async def start_exchange(game_id: str):
    try:
        session = await game_service.start_exchange(game_id)
        return to_game_response(session)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

@router.post("/{game_id}/exchange", response_model=GameResponse)
async def exchange_ingredient(game_id: str, request: ExchangeRequest):
    try:
        session = game_service.exchange_ingredient(
            game_id,
            request.offer_index,
            request.selected_index,
        )
        return to_game_response(session)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

@router.post("/{game_id}/exchange/skip", response_model=GameResponse)
async def skip_exchange(game_id: str):
    try:
        session = game_service.skip_exchange(game_id)
        return to_game_response(session)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

@router.post("/{game_id}/cook", response_model=GameResponse)
async def cook_game(game_id: str):
    try:
        session = await game_service.cook(game_id)
        return to_game_response(session)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e),
        )

@router.post("/{game_id}/evaluate", response_model=GameResponse)
async def evaluate_game(game_id: str):
    try:
        session = await game_service.evaluate(game_id)
        return to_game_response(session)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e),
        )