"""In-app notification queue."""
from .errors import NotFoundError
from .models import Notification
from .utils import new_id, today_iso

class NotificationQueue:
    def __init__(self, repo):
        self.repo=repo
    def send(self, recipient, subject, body, channel="in_app"):
        note=Notification(id=new_id("note_msg"),recipient=recipient,subject=subject,body=body,
                          channel=channel,created_on=today_iso())
        return self.repo.add("notifications",note)
    def inbox(self, recipient, unread_only=False):
        rows=[n for n in self.repo.all("notifications") if n.recipient==recipient]
        return [n for n in rows if not n.is_read] if unread_only else rows
    def mark_read(self, notification_id):
        note=self.repo.find("notifications",notification_id)
        if note is None:
            raise NotFoundError(f"notification not found: {notification_id}")
        note.is_read=True
        return note
    def unread_count(self, recipient=None):
        rows=self.repo.all("notifications")
        if recipient:
            rows=[n for n in rows if n.recipient==recipient]
        return sum(1 for n in rows if not n.is_read)
