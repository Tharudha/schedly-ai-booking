from datetime import datetime, timedelta
from google.oauth2 import service_account
from googleapiclient.discovery import build
from app.time_utils import to_colombo_tz



SCOPES = ["https://www.googleapis.com/auth/calendar"]
SERVICE_ACCOUNT_FILE = "google-service-account.json"
CALENDAR_ID = "tharudhaishanka@gmail.com"
SLOT_DURATION_MINUTES = 30


def get_calendar_service():
    creds = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=SCOPES
    )
    return build("calendar", "v3", credentials=creds)

def count_user_bookings(phone: str, booking_dt):
    service = get_calendar_service()

    start_of_day = booking_dt.replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    end_of_day = booking_dt.replace(
        hour=23, minute=59, second=59, microsecond=999999
    )

    events = service.events().list(
        calendarId=CALENDAR_ID,
        timeMin=start_of_day.isoformat(),
        timeMax=end_of_day.isoformat(),
        singleEvents=True
    ).execute().get("items", [])

    return sum(
        1 for e in events
        if phone in e.get("summary", "")
    )


def get_last_booking_time(phone: str):
    service = get_calendar_service()

    events = service.events().list(
        calendarId=CALENDAR_ID,
        singleEvents=True,
        orderBy="startTime",
        maxResults=10
    ).execute().get("items", [])

    user_events = [
        e for e in events
        if phone in e.get("summary", "")
    ]

    if not user_events:
        return None

    last_event = user_events[-1]
    return datetime.fromisoformat(
        last_event["start"]["dateTime"]
    )


def is_slot_available(date: str, time: str):
    service = get_calendar_service()

    start_dt = to_colombo_tz(
        datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
    )
    end_dt = start_dt + timedelta(minutes=SLOT_DURATION_MINUTES)

    body = {
        "timeMin": start_dt.isoformat(),
        "timeMax": end_dt.isoformat(),
        "items": [{"id": CALENDAR_ID}]
    }

    result = service.freebusy().query(body=body).execute()
    busy = result["calendars"][CALENDAR_ID]["busy"]

    return len(busy) == 0



def create_event(start_dt, phone, name=""):
    service = get_calendar_service()
    end_dt = start_dt + timedelta(minutes=SLOT_DURATION_MINUTES)

    label = name if name else phone


    event = {
        "summary": f"Appointment - {label}",
        "description": f"Phone: {phone}",
        "start": {"dateTime": start_dt.isoformat()},
        "end": {"dateTime": end_dt.isoformat()},
    }

    service.events().insert(
        calendarId=CALENDAR_ID,
        body=event
    ).execute()


def cancel_booking(phone: str, booking_dt):
    service = get_calendar_service()

    start_of_day = booking_dt.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_day = booking_dt.replace(hour=23, minute=59, second=59, microsecond=999999)

    events = service.events().list(
        calendarId=CALENDAR_ID,
        timeMin=start_of_day.isoformat(),
        timeMax=end_of_day.isoformat(),
        singleEvents=True
    ).execute().get("items", [])

    for event in events:
        start_str = event["start"].get("dateTime")
        if not start_str:
            continue

        event_start = to_colombo_tz(
            datetime.fromisoformat(start_str)
        )


        # 1️⃣ Same date
        if event_start.date() != booking_dt.date():
            continue

        # 2️⃣ Phone must match (use description, not summary)
        description = event.get("description", "")
        if phone not in description:
            continue

        # 3️⃣ Time tolerance ±30 minutes
        diff = abs((event_start - booking_dt).total_seconds())
        if diff <= 1800:  # 30 minutes
            service.events().delete(
                calendarId=CALENDAR_ID,
                eventId=event["id"]
            ).execute()
            return True
        

    return False

def get_busy_slots_for_date(date: str) -> set:
    service = get_calendar_service()

    start = to_colombo_tz(datetime.fromisoformat(f"{date} 00:00"))
    end = to_colombo_tz(datetime.fromisoformat(f"{date} 23:59"))

    body = {
        "timeMin": start.isoformat(),
        "timeMax": end.isoformat(),
        "items": [{"id": CALENDAR_ID}]
    }

    result = service.freebusy().query(body=body).execute()
    busy = result["calendars"][CALENDAR_ID]["busy"]

    busy_slots = set()

    for b in busy:
        start_dt = to_colombo_tz(datetime.fromisoformat(b["start"]))
        busy_slots.add(start_dt.strftime("%H:%M"))

    return busy_slots

