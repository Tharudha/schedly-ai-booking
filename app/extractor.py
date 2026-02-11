import re
from datetime import datetime, timedelta

# =========================================================
# CONSTANTS
# =========================================================

BOOKING_KEYWORDS = [
    "book", "schedule", "appointment", "reserve", "meeting"
]

TIME_REGEX = r"\b(\d{1,2})(?::(\d{2}))\b|\b(\d{1,2})\s?(am|pm)\b"


WEEKDAYS = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6
}
MONTH_ALIASES = {
    "jan": "january",
    "feb": "february",
    "mar": "march",
    "apr": "april",
    "may": "may",
    "jun": "june",
    "jul": "july",
    "aug": "august",
    "sep": "september",
    "sept": "september",
    "oct": "october",
    "nov": "november",
    "dec": "december",
}

def normalize_months(text: str) -> str:
    for short, full in MONTH_ALIASES.items():
        text = re.sub(
            rf"\b{short}\b",
            full,
            text,
            flags=re.IGNORECASE
        )
    return text


MONTHS = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12
}

# =========================================================
# HELPERS
# =========================================================

def normalize_ordinals(text: str) -> str:
    """3rd → 3, 21st → 21"""
    return re.sub(r'(\d+)(st|nd|rd|th)', r'\1', text, flags=re.IGNORECASE)


def normalize_of_phrase(text: str) -> str:
    """3 of july → 3 july"""
    return re.sub(
        r'(\d+)\s+of\s+(january|february|march|april|may|june|july|august|september|october|november|december)',
        r'\1 \2',
        text,
        flags=re.IGNORECASE
    )


def get_next_weekday(target_weekday: int):
    today = datetime.now().date()
    days_ahead = target_weekday - today.weekday()
    if days_ahead <= 0:
        days_ahead += 7
    return today + timedelta(days=days_ahead)


def extract_day_month(text: str):
    """Handles: 3 july, 12 august"""
    match = re.search(
        r'\b(\d{1,2})\s+(january|february|march|april|may|june|july|august|september|october|november|december)\b',
        text,
        flags=re.IGNORECASE
    )

    if not match:
        return None

    day = int(match.group(1))
    month = MONTHS[match.group(2).lower()]

    today = datetime.now().date()
    year = today.year

    try:
        candidate = datetime(year, month, day).date()
        if candidate < today:
            candidate = datetime(year + 1, month, day).date()
        return candidate.isoformat()
    except ValueError:
        return None

# =========================================================
# MAIN EXTRACTOR
# =========================================================

def extract_intent(text: str):
    # ---------- NORMALIZATION ----------
    text = normalize_ordinals(text)
    text = normalize_months(text)     
    text = normalize_of_phrase(text)

    text_lower = text.lower()
    today = datetime.now().date()

    # ---------- INTENT ----------
    intent = "unknown"
    for word in BOOKING_KEYWORDS:
        if word in text_lower:
            intent = "book_appointment"
            break

    # ---------- TIME ----------
    time = None
    match = re.search(TIME_REGEX, text_lower)

    if match:
        if match.group(1):  # HH:MM format
            hour = int(match.group(1))
            minute = int(match.group(2))
        else:               # am/pm format
            hour = int(match.group(3))
            minute = 0
            period = match.group(4)

            if period == "pm" and hour < 12:
                hour += 12
            if period == "am" and hour == 12:
                hour = 0

        time = f"{hour:02d}:{minute:02d}"


    # ---------- DATE ----------
    date = None

    if "today" in text_lower:
        date = today.isoformat()

    elif "tomorrow" in text_lower:
        date = (today + timedelta(days=1)).isoformat()

    else:
        for day_name, day_index in WEEKDAYS.items():
            if f"next {day_name}" in text_lower:
                date = get_next_weekday(day_index).isoformat()
                break

    if not date and "next month" in text_lower:
        year = today.year
        month = today.month + 1
        if month > 12:
            month = 1
            year += 1
        date = datetime(year, month, 1).date().isoformat()

    if not date:
        date = extract_day_month(text_lower)


    return {
        "intent": intent,
        "date": date,
        "time": time,
    }
