# /api/calendar.ics (iOS Save-the-dates) + OpenAPI listing for the Vihaan & Tara invite
import os
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL").rstrip("/")
UA = {"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"}


def test_calendar_get():
    r = requests.get(f"{BASE_URL}/api/calendar.ics", headers=UA, timeout=20)
    assert r.status_code == 200
    assert r.headers["content-type"].lower().replace(" ", "") == "text/calendar;charset=utf-8"
    body = r.text
    assert body.startswith("BEGIN:VCALENDAR") and body.rstrip().endswith("END:VCALENDAR")
    assert body.count("BEGIN:VEVENT") == 5
    assert "TZID:Asia/Kolkata" in body and "\r\n" in body
    assert "inline" in r.headers.get("content-disposition", "")


def test_calendar_head():
    r = requests.head(f"{BASE_URL}/api/calendar.ics", headers=UA, timeout=20)
    assert r.status_code == 200
    assert r.headers["content-type"].lower().replace(" ", "") == "text/calendar;charset=utf-8"
    assert r.text == ""


def test_openapi_lists_calendar():
    r = requests.get(f"{BASE_URL}/api/openapi.json", headers=UA, timeout=20)
    assert r.status_code == 200
    paths = r.json()["paths"]
    assert "/api/calendar.ics" in paths
    assert "get" in paths["/api/calendar.ics"] and "head" in paths["/api/calendar.ics"]
