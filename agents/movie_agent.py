from datetime import date, timedelta
import time

from services.scraper import (
    get_alamo_lakeline_unique_movies,
    get_lakeline_sessions_for_slug,
    get_presentation_details
)

from services.movie_memory import get_new_titles, upsert_seen_movies
from services.movie_overview import build_movie_overview


def get_leaving_soon(
    theater: str = "alamo_lakeline",
    days_ahead: int = 11,
    max_movies: int = 50,
    max_seconds: int = 10,
):
    start_time = time.time()

    today = date.today()
    cutoff = today + timedelta(days=days_ahead)

    results = []

    movies = get_alamo_lakeline_unique_movies()[:max_movies]

    for movie in movies:
        # ⏱️ stop if taking too long
        if time.time() - start_time > max_seconds:
            break

        title = movie["title"]
        variants = movie["variants"]

        all_sessions = []
        for slug in variants:
            try:
                all_sessions.extend(get_lakeline_sessions_for_slug(slug))
            except Exception:
                continue

        if not all_sessions:
            continue

        unique_dates = sorted({
            s["business_date"]
            for s in all_sessions
            if s.get("business_date")
        })

        if not unique_dates:
            continue

        last_date = unique_dates[-1]

        if str(today) <= last_date <= str(cutoff):
            results.append({
                "title": title,
                "last_showing_date": last_date,
                "show_dates": unique_dates,
                "session_count": len(all_sessions),
            })

    results.sort(key=lambda x: x["last_showing_date"])

    return {
        "theater": theater,
        "checked_on": str(today),
        "days_ahead": days_ahead,
        "checked_movie_count": len(movies),
        "elapsed_seconds": round(time.time() - start_time, 2),
        "leaving_soon": results,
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