def build_movie_overview(movie_details: dict) -> dict:
    show = movie_details.get("show", {})

    return {
        "title": show.get("title"),
        "headline": show.get("headline"),
        "description": show.get("description"),
        "runtime_minutes": show.get("runtimeMinutes"),
        "certification": show.get("certification"),
        "genres": show.get("genres", []),
    }