import httpx
def test_calendar_ics():
    r = httpx.get("http://localhost:8001/api/calendar.ics", timeout=20)
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/calendar")
    assert "TZID:Asia/Kolkata" in r.text and r.text.count("BEGIN:VEVENT") >= 1
