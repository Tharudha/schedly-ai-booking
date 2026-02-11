import gspread
from datetime import datetime
from google.oauth2 import service_account
import pytz

TZ = pytz.timezone("Asia/Colombo")

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

SERVICE_ACCOUNT_FILE = "google-service-account.json"
SPREADSHEET_NAME = "AI Appointment CRM"


def get_sheet():
    creds = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=SCOPES
    )
    client = gspread.authorize(creds)
    return client.open(SPREADSHEET_NAME).worksheet("logs")




def log_booking(name, phone, date, time, status, reason="", booked_at=None):
    sheet = get_sheet()   # ✅ THIS LINE FIXES IT

    if not booked_at:
        booked_at = datetime.now(TZ).isoformat()

    sheet.append_row([
        name,
        f"'{phone}", 
        date,
        time,
        status,
        reason,
        booked_at
    ], value_input_option="USER_ENTERED")
