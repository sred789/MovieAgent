import requests

LAKELINE_VENUE_SCHEDULE_URL = "https://drafthouse.com/s/mother/v2/schedule/venue/lakeline"
AUSTIN_PRESENTATION_URL = "https://drafthouse.com/s/mother/v2/schedule/presentation/austin/{slug}"

LAKELINE_CINEMA_ID = "0007"


def _get_json(url: str):
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json",
    }
    response = requests.get(url, headers=headers, timeout=30)
    response.raise_for_status()
    return response.json()


def fetch_alamo_lakeline_schedule():
    return _get_json(LAKELINE_VENUE_SCHEDULE_URL)


def fetch_alamo_presentation(slug: str):
    return _get_json(AUSTIN_PRESENTATION_URL.format(slug=slug))


def get_alamo_lakeline_unique_movies():
    payload = fetch_alamo_lakeline_schedule()
    presentations = payload.get("data", {}).get("presentations", [])

    seen = {}

    for p in presentations:
        show = p.get("show") or {}
        title = show.get("title")
        slug = p.get("slug")
        if not title or not slug:
            continue

        if title not in seen:
            seen[title] = {
                "title": title,
                "variants": [],
                "primary_slug": slug,
            }

        seen[title]["variants"].append(slug)

    return sorted(seen.values(), key=lambda x: x["title"])


def get_lakeline_sessions_for_slug(slug: str):
    payload = fetch_alamo_presentation(slug)

    sessions = payload.get("data", {}).get("sessions", [])
    lakeline_sessions = []

    for session in sessions:
        if session.get("cinemaId") != LAKELINE_CINEMA_ID:
            continue

        lakeline_sessions.append({
            "session_id": session.get("sessionId"),
            "business_date": session.get("businessDateClt"),
            "show_time": session.get("showTimeClt"),
            "show_time_utc": session.get("showTimeUtc"),
            "attributes": session.get("sessionAttributeSlugs", []),
        })

    lakeline_sessions.sort(key=lambda s: (s["business_date"], s["show_time"]))
    return lakeline_sessions

def get_presentation_details(slug: str):
    payload = fetch_alamo_presentation(slug)
    return payload.get("data", {}).get("presentation", {})