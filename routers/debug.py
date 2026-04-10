from fastapi import APIRouter, Query

from services.scraper import (
    get_alamo_lakeline_unique_movies,
    save_alamo_lakeline_schedule_json,
    save_alamo_requests_after_click,
    save_alamo_presentation_json,
)

router = APIRouter()


@router.get("/schedule")
def debug_schedule():
    return get_alamo_lakeline_unique_movies()


@router.get("/schedule/save")
def debug_schedule_save():
    return save_alamo_lakeline_schedule_json()


@router.get("/requests/after-click/save")
def debug_requests_after_click():
    return save_alamo_requests_after_click()


@router.get("/presentation/save")
def debug_presentation(slug: str = Query(...)):
    return save_alamo_presentation_json(slug)