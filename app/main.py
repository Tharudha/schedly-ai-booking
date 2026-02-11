from fastapi import FastAPI
from fastapi.responses import Response
from fastapi import Request
from app.extractor import extract_intent
from app.rules import validate_booking
from app.rules import can_modify
from app.calendar import cancel_booking, is_slot_available, create_event
from app.crm import log_booking
from datetime import datetime
import pytz 
from app.time_utils import to_colombo_tz

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



TZ = pytz.timezone("Asia/Colombo")

DEMO_MODE = True
if DEMO_MODE:
    print("⚠️ Running in DEMO MODE (Vapi voice)")


# 🔐 In-memory session store (Week 3 level)
call_sessions = {}

def process_booking_message(session_id, text, phone, name, payload):
    action = (payload.get("action") or "").lower().strip()
    date = payload.get("date")
    time = payload.get("time")
    phone = phone.strip()


    print("🧭 ACTION RECEIVED:", action)

    # ---------------- PREVIEW ----------------
    if action == "preview":
        return {
            "reply": f"I am booking {date} at {time}. Click confirm."
        }

    # ---------------- CONFIRM ----------------
    if action == "confirm":
        print("📥 CONFIRM REQUEST:", payload)

        ok, errors = validate_booking(date, time, phone, name)
        if not ok:
            log_booking(
                print("🧾 LOGGING:", name, phone, date, time),
                name=name,
                phone=phone,
                date=date,
                time=time,
                status="validation_failed",
                reason=" | ".join(errors)
            )
            return {
                "success": False,
                "message": " ".join(errors)
            }

        # 🔥 FINAL availability check (single source of truth)
        if not is_slot_available(date, time):
            log_booking(
                name=name,
                phone=phone,
                date=date,
                time=time,
                status="confirm_failed",
                reason="Slot already taken"
            )
            return {
                "success": False,
                "message": "Slot already taken."
            }

        booking_dt = to_colombo_tz(
            datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
        )

        try:
            create_event(
                booking_dt,
                phone=phone,
                name=name
            )
        except Exception as e:
            log_booking(
                name=name,
                phone=phone,
                date=date,
                time=time,
                status="calendar_error",
                reason=str(e)
            )
            return {
                "success": False,
                "message": "Calendar error. Please try again."
            }

        booked_at = datetime.now(TZ).isoformat()

        log_booking(
            name=name,
            phone=phone,
            date=date,
            time=time,
            status="confirmed",
            reason="slot booked successfully",
            booked_at=booked_at
        )

        return {
            "success": True,
            "message": "Appointment confirmed",
            "booking": {
                "name": name,
                "phone": phone,
                "date": date,
                "time": time,
                "booked_at": booked_at
            }
        }

    return {"reply": "Invalid request"}



@app.post("/message")
def handle_message(payload: dict):
    try:
        phone = payload.get("phone")
        name = payload.get("name")
        date = payload.get("date")
        time = payload.get("time")
        action = payload.get("action")

        if action == "confirm":
            if not all([name, phone, date, time]):
                return {
                    "success": False,
                    "message": "Missing booking details"
                }

        return process_booking_message(
            session_id="ui",
            text="",
            phone=phone,
            name=name,
            payload=payload
        )

    except Exception as e:
        print("❌ /message ERROR:", e)
        return {
            "success": False,
            "message": "Server error"
        }


@app.post("/cancel")
def cancel(data: dict):
    try:
        booked_at = data.get("booked_at")
        phone = data.get("phone")
        date = data.get("date")
        time = data.get("time")
        name = data.get("name", "").strip()

        # ---- Hard validation (NO CRASHES) ----
        if not booked_at:
            return {
                "status": "error",
                "message": "Missing booking reference."
            }

        if not phone or not date or not time:
            return {
                "status": "error",
                "message": "Incomplete booking details."
            }

        if not can_modify(booked_at):
            return {
                "status": "blocked",
                "message": "You can cancel only within 24 hours of booking."
            }

        booking_dt = to_colombo_tz(
            datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
        )

        success = cancel_booking(phone, booking_dt)

        if not success:
            log_booking(
                name=name,
                phone=phone,
                date=date,
                time=time,
                status="cancel_failed",
                reason="No matching booking found"
            )
            return {
                "status": "error",
                "message": "No matching appointment found"
            }

        log_booking(
            name=name,
            phone=phone,
            date=date,
            time=time,
            status="cancelled",
            reason="User requested cancellation",
            booked_at=booked_at
        )

        return {
            "status": "cancelled",
            "message": "Appointment cancelled successfully"
        }

    except Exception as e:
        # 🔥 THIS LINE SAVES YOU FROM FAKE CORS ERRORS
        print("❌ CANCEL ERROR:", e)
        return {
            "status": "error",
            "message": "Server error while cancelling booking."
        }


@app.post("/reschedule")
def reschedule(data: dict):

    if not can_modify(data.get("booked_at")):
        return {
            "status": "blocked",
            "message": "You can reschedule only within 24 hours of booking."
        }

    name = data.get("name")
    phone = data.get("phone")
    old_date = data.get("old_date")
    old_time = data.get("old_time")
    new_date = data.get("new_date")
    new_time = data.get("new_time")

    if not all([name, phone, old_date, old_time, new_date, new_time]):
        return {
            "status": "error",
            "message": "Incomplete reschedule data."
        }

    old_dt = to_colombo_tz(
        datetime.strptime(f"{old_date} {old_time}", "%Y-%m-%d %H:%M")
    )

    new_dt = to_colombo_tz(
        datetime.strptime(f"{new_date} {new_time}", "%Y-%m-%d %H:%M")
    )

    # 1️⃣ Check new slot availability
    if not is_slot_available(new_date, new_time):
        log_booking(
            name=name,
            phone=phone,
            date=new_date,
            time=new_time,
            status="reschedule_failed",
            reason="New slot already taken"
        )
        return {
            "status": "error",
            "message": "New slot already taken."
        }

    # 2️⃣ Cancel old event
    cancelled = cancel_booking(phone, old_dt)
    if not cancelled:
        return {
            "status": "error",
            "message": "Original booking not found."
        }

    # 3️⃣ 🔥 CREATE NEW CALENDAR EVENT (THIS WAS MISSING)
    create_event(
        start_dt=new_dt,
        phone=phone,
        name=name
    )

    # 4️⃣ Log reschedule (NEW ROW)
    booked_at = datetime.now(TZ).isoformat()
    log_booking(
        name=name,
        phone=phone,
        date=new_date,
        time=new_time,
        status="rescheduled",
        reason=f"From {old_date} {old_time}",
        booked_at=booked_at
    )

    return {
        "status": "rescheduled",
        "message": "Booking rescheduled successfully.",
        "booking": {
            "name": name,
            "phone": phone,
            "date": new_date,
            "time": new_time,
            "booked_at": booked_at
        }
    }


def vapi_say(text: str):
    return {
        "type": "response.create",
        "response": {
            "modalities": ["text"],
            "instructions": text,
        }
    }





@app.post("/voice/process")
async def voice_process(request: Request):
    print("🔥 VAPI WEBHOOK HIT")

    body = await request.body()
    if not body:
        return vapi_say("I can help you book an appointment.")

    data = await request.json()
    print("📦 PAYLOAD:", data)

    if data.get("type") != "message":
        return vapi_say("I can help you book an appointment.")

    call_id = data.get("call", {}).get("id", "unknown")

    message = data.get("message", {})
    speech_text = message.get("content", "").strip()

    if not speech_text:
        return vapi_say("Please tell me the date you want to book.")

    return vapi_say("Voice booking not implemented yet.")


from datetime import timedelta
import pytz
from app.calendar import get_busy_slots_for_date

@app.get("/availability")
def availability(date: str):
    start = to_colombo_tz(datetime.fromisoformat(f"{date} 09:00"))
    end = to_colombo_tz(datetime.fromisoformat(f"{date} 17:00"))

    busy_slots = get_busy_slots_for_date(date)  # 🔥 ONE CALL
    slots = []

    while start + timedelta(minutes=30) <= end:
        t = start.strftime("%H:%M")
        if t not in busy_slots:
            slots.append(t)
        start += timedelta(minutes=30)

    return {
        "date": date,
        "available_slots": slots
    }









































































