from models.customer import CustomerRequest
from fastapi import APIRouter, HTTPException

from api.schemas.game import (
    CreateGameRequest,
    GameResponse,
    to_game_response,
)
from services.game_service import GameService


router = APIRouter(
    prefix="/games",
    tags=["Games"],
)

game_service = GameService()

@router.post("", response_model=GameResponse, status_code=201)
async def create_game(request: CreateGameRequest):
    try:
        session = await game_service.create_session(
            customer_request=CustomerRequest(
                description=request.customer_description,
                required_ingredient_count=request.required_ingredient_count,
            )
        )

        return to_game_response(session)

    except Exception as e:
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