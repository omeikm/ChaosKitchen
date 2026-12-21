from fastapi import APIRouter, Depends, HTTPException

from api.dependencies import get_player_id
from api.schemas.game import (
    ExchangeRequest,
    GameResponse,
    to_game_response,
)
from models.game import GameSession
from services.game_service import GameService


router = APIRouter(
    prefix="/games",
    tags=["Games"],
)

game_service = GameService()

import traceback


def get_owned_game(
    game_id: str,
    player_id: str = Depends(get_player_id),
) -> GameSession:
    try:
        return game_service.get_owned_session(game_id, player_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail="Game not found",
        ) from exc


@router.post("", response_model=GameResponse, status_code=201)
async def create_game(player_id: str = Depends(get_player_id)):
    try:
        session = await game_service.create_session(player_id)
        return to_game_response(session)

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=str(e),
        )

@router.get("/{game_id}", response_model=GameResponse)
async def get_game(
    session: GameSession = Depends(get_owned_game),
):
    return to_game_response(session)

@router.post("/{game_id}/draft/start", response_model=GameResponse)
async def start_draft(session: GameSession = Depends(get_owned_game)):
    try:
        session = await game_service.start_draft(session.id)
        return to_game_response(session)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

@router.post("/{game_id}/draft/take", response_model=GameResponse)
async def take_offer(session: GameSession = Depends(get_owned_game)):
    try:
        session = await game_service.take_offer(session.id)
        return to_game_response(session)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

@router.post("/{game_id}/draft/skip", response_model=GameResponse)
async def skip_offer(session: GameSession = Depends(get_owned_game)):
    try:
        session = await game_service.skip_offer(session.id)
        return to_game_response(session)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

@router.post("/{game_id}/exchange/start", response_model=GameResponse)
async def start_exchange(session: GameSession = Depends(get_owned_game)):
    try:
        session = await game_service.start_exchange(session.id)
        return to_game_response(session)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

@router.post("/{game_id}/exchange", response_model=GameResponse)
async def exchange_ingredient(
    request: ExchangeRequest,
    session: GameSession = Depends(get_owned_game),
):
    try:
        session = game_service.exchange_ingredient(
            session.id,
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
async def skip_exchange(session: GameSession = Depends(get_owned_game)):
    try:
        session = game_service.skip_exchange(session.id)
        return to_game_response(session)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

@router.post("/{game_id}/cook", response_model=GameResponse)
async def cook_game(session: GameSession = Depends(get_owned_game)):
    try:
        session = await game_service.cook(session.id)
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
async def evaluate_game(session: GameSession = Depends(get_owned_game)):
    try:
        session = await game_service.evaluate(session.id)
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