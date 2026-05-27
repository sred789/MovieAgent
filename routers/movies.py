from fastapi import APIRouter, Query
from agents.movie_agent import (
    get_new_movies_with_overviews,
    get_showing_this_week,
)

router = APIRouter()


@router.get("/this-week")
def movies_this_week(
    theater: str = Query("alamo_lakeline"),
    days_ahead: int = Query(7),
):
    return get_showing_this_week(theater, days_ahead)


@router.get("/new")
def movies_new():
    return get_new_movies_with_overviews()