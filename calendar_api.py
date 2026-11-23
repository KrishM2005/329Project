"""Calendar adapters. Google writes only after confirmation in the CLI."""
from datetime import datetime
from hashlib import sha256
from pathlib import Path


def event_id(course, exam, day):
    return sha256(f"cosc329|{course}|{exam.isoformat()}|{day}".encode()).hexdigest()


class MockCalendar:
    def __init__(self, busy=()):
        self.fixed = list(busy)
        self.events = {}

    def busy(self, start, end):
        return self.fixed + [(datetime.fromisoformat(e["start"]["dateTime"]),
                              datetime.fromisoformat(e["end"]["dateTime"]))
                             for e in self.events.values()]

    def existing(self, key):
        return self.events.get(key)

    def insert(self, event):
        self.events.setdefault(event["id"], event)
        return self.events[event["id"]]


class GoogleCalendar:
    def __init__(self, service, calendar_id="primary"):
        self.service = service
        self.calendar_id = calendar_id

    @classmethod
    def connect(cls):
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        scopes = ["https://www.googleapis.com/auth/calendar.events",
                  "https://www.googleapis.com/auth/calendar.freebusy"]
        token = Path("token.json")
        cred = Credentials.from_authorized_user_file(str(token), scopes) if token.exists() else None
        if not cred or not cred.valid:
            if cred and cred.expired and cred.refresh_token:
                cred.refresh(Request())
            else:
                cred = InstalledAppFlow.from_client_secrets_file(
                    "credentials.json", scopes).run_local_server(port=0)
            token.write_text(cred.to_json())
        return cls(build("calendar", "v3", credentials=cred))

    def existing(self, key):
        from googleapiclient.errors import HttpError
        try:
            return self.service.events().get(calendarId=self.calendar_id, eventId=key).execute()
        except HttpError as exc:
            if exc.resp.status == 404:
                return None
            raise

    def busy(self, start, end):
        response = self.service.freebusy().query(body={
            "timeMin": start.isoformat(), "timeMax": end.isoformat(),
            "items": [{"id": self.calendar_id}]}).execute()
        calendar = response["calendars"][self.calendar_id]
        if calendar.get("errors"):
            raise RuntimeError("Availability lookup failed: " + str(calendar["errors"]))
        return [(datetime.fromisoformat(v["start"]), datetime.fromisoformat(v["end"]))
                for v in calendar["busy"]]

    def insert(self, event):
        from googleapiclient.errors import HttpError
        try:
            return self.service.events().insert(calendarId=self.calendar_id, body=event).execute()
        except HttpError as exc:
            if exc.resp.status == 409:
                existing = self.existing(event["id"])
                if existing:
                    return existing
            raise
