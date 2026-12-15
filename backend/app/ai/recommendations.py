
from collections import Counter
from datetime import date, datetime


def get_value(item, key, default=None):
    if isinstance(item, dict):
        return item.get(key, default)

    return getattr(item, key, default)


def is_upcoming(event):
    event_date = get_value(event, "date")

    if not event_date:
        return False

    try:
        if isinstance(event_date, str):
            event_date = datetime.fromisoformat(
                event_date.replace("Z", "+00:00")
            ).date()
        elif isinstance(event_date, datetime):
            event_date = event_date.date()
        elif not isinstance(event_date, date):
            return False

        return event_date >= date.today()

    except (ValueError, TypeError):
        return False


def recommend_events(user_id, events, rsvps, limit=5):
    """Recommend upcoming events based on valid RSVP history."""

    user_rsvps = [
        rsvp for rsvp in rsvps
        if get_value(rsvp, "user_id") == user_id
        and get_value(rsvp, "status", "confirmed")
        in ("confirmed", "attended")
    ]

    if not user_rsvps:
        return []

    registered_event_ids = {
        get_value(rsvp, "event_id")
        for rsvp in user_rsvps
    }

    event_categories = {
        get_value(event, "id"): get_value(event, "category")
        for event in events
    }

    preferred_categories = Counter(
        event_categories.get(get_value(rsvp, "event_id"))
        for rsvp in user_rsvps
        if event_categories.get(get_value(rsvp, "event_id"))
    )

    recommendations = [
        event for event in events
        if get_value(event, "id") not in registered_event_ids
        and get_value(event, "category") in preferred_categories
        and is_upcoming(event)
    ]

    recommendations.sort(
        key=lambda event: preferred_categories[
            get_value(event, "category")
        ],
        reverse=True
    )

    return recommendations[:limit]

