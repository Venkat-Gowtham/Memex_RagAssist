"""
Google Calendar Service
Handles OAuth2 authentication and event creation via the Google Calendar API.

First-time setup:
  1. Go to https://console.cloud.google.com
  2. Create a project → Enable "Google Calendar API"
  3. Credentials → Create OAuth 2.0 Client ID → Desktop App
  4. Download JSON → save as backend/credentials.json
  5. First run will open browser for consent → saves token.json automatically
"""
import os
import re
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path

logger = logging.getLogger(__name__)

SCOPES = ["https://www.googleapis.com/auth/calendar"]
CREDS_FILE  = Path(__file__).parent.parent.parent / "credentials.json"
TOKEN_FILE  = Path(__file__).parent.parent.parent / "token.json"

# IST = UTC+5:30
IST = timezone(timedelta(hours=5, minutes=30))

def _get_tz(tz_name: str = "Asia/Kolkata"):
    """Safely get a timezone object — tries ZoneInfo, then pytz, falls back to IST offset."""
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(tz_name)
    except Exception:
        pass
    try:
        import pytz
        return pytz.timezone(tz_name)
    except Exception:
        pass
    # Hard fallback: IST offset
    return IST


# ── Auth ──────────────────────────────────────────────────────────────────────
def _get_calendar_service():
    """Return an authenticated Google Calendar API client."""
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    if not CREDS_FILE.exists():
        raise FileNotFoundError(
            "credentials.json not found in backend/.\n"
            "Setup: https://console.cloud.google.com → Enable Calendar API → "
            "OAuth Desktop credentials → Download JSON → save as backend/credentials.json"
        )

    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDS_FILE), SCOPES)
            # Opens browser for consent — saves token for future runs
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "w") as f:
            f.write(creds.to_json())

    return build("calendar", "v3", credentials=creds)


# ── Natural language time parser ──────────────────────────────────────────────
def _parse_event_time(text: str, user_tz: str = "Asia/Kolkata"):
    """
    Parse natural language date/time from event description.
    Returns (start_dt, end_dt) as timezone-aware datetimes.

    Handles:
      - "today at 6pm", "tomorrow at 18:00"
      - "6:00pm", "6pm", "18:00"
      - "for 30 minutes", "for 1 hour", "for 2 hours"
    """
    tz   = ZoneInfo(user_tz)
    now  = datetime.now(tz)
    text = text.lower()

    # ── Date resolution ───────────────────────────────────────────────────────
    if "tomorrow" in text:
        base_date = (now + timedelta(days=1)).date()
    elif "day after" in text:
        base_date = (now + timedelta(days=2)).date()
    else:
        base_date = now.date()  # default: today

    # ── Time resolution ───────────────────────────────────────────────────────
    hour, minute = now.hour + 1, 0  # default: 1 hour from now

    # Match: 6:30pm / 6:30 pm / 18:30
    m = re.search(r'(\d{1,2}):(\d{2})\s*(am|pm)?', text)
    if m:
        hour, minute = int(m.group(1)), int(m.group(2))
        meridiem = m.group(3)
        if meridiem == "pm" and hour < 12:
            hour += 12
        elif meridiem == "am" and hour == 12:
            hour = 0
    else:
        # Match: 6pm / 6 pm / 18
        m = re.search(r'(\d{1,2})\s*(am|pm)', text)
        if m:
            hour = int(m.group(1))
            if m.group(2) == "pm" and hour < 12:
                hour += 12
            elif m.group(2) == "am" and hour == 12:
                hour = 0

    # ── Duration resolution ───────────────────────────────────────────────────
    duration_minutes = 60  # default 1 hour

    m = re.search(r'for\s+(\d+)\s*hour', text)
    if m:
        duration_minutes = int(m.group(1)) * 60

    m = re.search(r'for\s+(\d+)\s*min', text)
    if m:
        duration_minutes = int(m.group(1))

    start_dt = datetime(base_date.year, base_date.month, base_date.day,
                        hour, minute, tzinfo=tz)
    end_dt   = start_dt + timedelta(minutes=duration_minutes)

    return start_dt, end_dt, duration_minutes


# ── Create event ──────────────────────────────────────────────────────────────
def create_google_calendar_event(title: str, description: str = "",
                                  start_dt: datetime = None, end_dt: datetime = None,
                                  user_tz: str = "Asia/Kolkata") -> dict:
    """Create an event on Google Calendar. Returns the created event dict."""
    service = _get_calendar_service()

    if start_dt is None:
        tz = ZoneInfo(user_tz)
        start_dt = datetime.now(tz) + timedelta(hours=1)
        end_dt   = start_dt + timedelta(hours=1)

    event_body = {
        "summary": title,
        "description": description,
        "start": {
            "dateTime": start_dt.isoformat(),
            "timeZone": user_tz,
        },
        "end": {
            "dateTime": end_dt.isoformat(),
            "timeZone": user_tz,
        },
        "reminders": {
            "useDefault": False,
            "overrides": [
                {"method": "popup",  "minutes": 15},
                {"method": "email",  "minutes": 30},
            ],
        },
    }

    created = service.events().insert(calendarId="primary", body=event_body).execute()
    return created
