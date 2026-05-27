from datetime import date, timedelta
import time

from services.scraper import (
    get_alamo_lakeline_unique_movies,
    get_lakeline_sessions_for_slug,
    get_presentation_details
)

from services.movie_memory import get_new_titles, upsert_seen_movies
from services.movie_overview import build_movie_overview


def get_showing_this_week(
    theater: str = "alamo_lakeline",
    days_ahead: int = 7,
    max_movies: int = 80,
    max_seconds: int = 25,
):
    start_time = time.time()

    today = date.today()
    cutoff = today + timedelta(days=days_ahead)
    today_str = str(today)
    cutoff_str = str(cutoff)

    results = []
    movies = get_alamo_lakeline_unique_movies()[:max_movies]

    for movie in movies:
        if time.time() - start_time > max_seconds:
            break

        all_sessions = []
        for slug in movie["variants"]:
            try:
                all_sessions.extend(get_lakeline_sessions_for_slug(slug))
            except Exception:
                continue

        week_dates = sorted({
            s["business_date"]
            for s in all_sessions
            if s.get("business_date") and today_str <= s["business_date"] <= cutoff_str
        })
        if not week_dates:
            continue

        week_session_count = sum(
            1 for s in all_sessions
            if s.get("business_date") and today_str <= s["business_date"] <= cutoff_str
        )

        results.append({
            "title": movie["title"],
            "primary_slug": movie["primary_slug"],
            "next_show_date": week_dates[0],
            "last_show_date": week_dates[-1],
            "show_dates": week_dates,
            "session_count": week_session_count,
        })

    results.sort(key=lambda x: (x["next_show_date"], x["title"]))

    return {
        "theater": theater,
        "checked_on": today_str,
        "window_end": cutoff_str,
        "days_ahead": days_ahead,
        "checked_movie_count": len(movies),
        "elapsed_seconds": round(time.time() - start_time, 2),
        "showing_count": len(results),
        "showing_this_week": results,
    }


def get_new_movies_with_overviews():
    movies = get_alamo_lakeline_unique_movies()
    titles = [movie["title"] for movie in movies]

    new_titles = set(get_new_titles(titles))

    new_movies = []
    for movie in movies:
        if movie["title"] not in new_titles:
            continue

        details = get_presentation_details(movie["primary_slug"])
        overview = build_movie_overview(details)

        new_movies.append({
            "title": movie["title"],
            "primary_slug": movie["primary_slug"],
            "overview": overview,
        })

    upsert_seen_movies(titles)

    return {
        "new_movie_count": len(new_movies),
        "new_movies": new_movies,
    }