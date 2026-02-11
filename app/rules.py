# IMPORTANT:
# Google Calendar is the single source of truth.
# Do NOT add in-memory state here.

from datetime import datetime,timedelta ,time as dtime 
from app.calendar import (
    is_slot_available,
    count_user_bookings,
    get_last_booking_time
)
from app.crm import log_booking
from app.time_utils import to_colombo_tz


import pytz
TZ = pytz.timezone("Asia/Colombo")

def can_modify(booking_timestamp: str) -> bool:
    booked_at = to_colombo_tz(
        datetime.fromisoformat(booking_timestamp)
    )
    now = datetime.now(TZ)
    return now - booked_at <= timedelta(hours=24)



WORKING_HOURS_START = dtime(9,0) #
WORKING_HOURS_END = dtime(17, 0)
SLOT_DURATION_MINUTES = 30

MIN_NOTICE_MINUTES = 120          # Rule 1
MAX_DAYS_AHEAD = 30               # Rule 2
MAX_BOOKINGS_PER_DAY = 3          # Rule 3
COOLDOWN_HOURS = 24               # Rule 4

def validate_booking(date: str, time: str, phone: str, name: str = ""):
    phone = phone.strip()
    errors = []

    if not date:
        errors.append("Missing booking date")
    if not time:
        errors.append("Missing booking time")

    if errors:
        return False, errors

    booking_dt = to_colombo_tz(
        datetime.fromisoformat(f"{date} {time}")
    )

    now = datetime.now(TZ)

    if booking_dt <= now:
        errors.append("Cannot book in the past")

    if not (WORKING_HOURS_START <= booking_dt.time() <= WORKING_HOURS_END):
        errors.append("Outside working hours (9am–5pm)")

    if booking_dt < now + timedelta(minutes=MIN_NOTICE_MINUTES):
        errors.append("Booking must be at least 2 hours in advance")

    if booking_dt.date() > (now.date() + timedelta(days=MAX_DAYS_AHEAD)):
        errors.append("Bookings allowed only up to 30 days in advance")

    daily_count = count_user_bookings(phone, booking_dt)
    if daily_count >= MAX_BOOKINGS_PER_DAY:
        errors.append("Maximum 3 bookings allowed per day")

    last_booking = get_last_booking_time(phone)
    if last_booking and now - last_booking < timedelta(hours=COOLDOWN_HOURS):
        errors.append("Please wait 24 hours before booking again")

    # 🔥 THIS WAS MISSING
    if not is_slot_available(date, time):
        errors.append("Slot already taken")

    if errors:
        return False, errors

    return True, []
