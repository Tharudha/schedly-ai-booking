from datetime import datetime
import pytz

TZ = pytz.timezone("Asia/Colombo")

def to_colombo_tz(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return TZ.localize(dt)
    return dt.astimezone(TZ)
