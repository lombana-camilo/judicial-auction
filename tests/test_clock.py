from datetime import UTC, datetime

from helpers import clock


def test_today_follows_bogota_not_utc(monkeypatch):
    # 02:00 UTC on 1 Dec is still 30 Nov in Bogotá (UTC-5)
    fixed = datetime(2026, 12, 1, 2, 0, tzinfo=UTC)

    class FixedDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed.astimezone(tz) if tz else fixed

    monkeypatch.setattr(clock, "datetime", FixedDatetime)

    assert clock.portal_today().isoformat() == "2026-11-30"
