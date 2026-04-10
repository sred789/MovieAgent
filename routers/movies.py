from fastapi import APIRouter, Query
from agents.movie_agent import get_leaving_soon, get_new_movies_with_overviews

router = APIRouter()


@router.get("/leaving-soon")
def movies_leaving_soon(
    theater: str = Query("alamo_lakeline"),
    days_ahead: int = Query(11),
):
    return get_leaving_soon(theater, days_ahead)


@router.get("/new")
def movies_new():
    return get_new_movies_with_overviews()