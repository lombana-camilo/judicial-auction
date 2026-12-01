from datetime import date, datetime
from zoneinfo import ZoneInfo

# The portal publishes dates in Colombian time. Containers run in UTC, where "today" changes
# at 19:00 Bogotá time, so date windows are computed in the portal's time zone.
PORTAL_TZ = ZoneInfo("America/Bogota")


def portal_today() -> date:
    return datetime.now(PORTAL_TZ).date()
