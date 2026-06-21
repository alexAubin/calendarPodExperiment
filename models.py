import enum
import os
import uuid
from pathlib import Path

from datetime import datetime
from common import db

###################################################

class LocalFileStore:
    def __init__(self, base_path="uploads"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def save(self, file_storage, subdir=""):
        """
        file_storage = werkzeug FileStorage (Flask request.files["file"])
        """
        ext = Path(file_storage.filename).suffix
        filename = f"{uuid.uuid4().hex}{ext}"

        dir_path = self.base_path / subdir
        dir_path.mkdir(parents=True, exist_ok=True)

        full_path = dir_path / filename
        file_storage.save(full_path)

        return str(full_path)

    def delete(self, path):
        try:
            os.remove(path)
        except FileNotFoundError:
            pass

###################################################

# -------------------------
# Core models
# -------------------------

class Sector(db.Model):
    """
    Represents a geographic zone:
    city, neighborhood, region, country, etc.
    """
    __tablename__ = "sectors"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False, unique=True)

    places = db.relationship("Place", backref="sector", lazy=True)


class Place(db.Model):
    __tablename__ = "places"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(255), nullable=False)
    address = db.Column(db.String(512), nullable=False)

    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)

    sector_id = db.Column(db.Integer, db.ForeignKey("sectors.id"), nullable=True)

    events = db.relationship("Event", backref="place", lazy=True)


class Event(db.Model):
    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)

    # Core fields
    published = db.Column(db.Boolean, default=False, nullable=False)

    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(8 * 1024), nullable=False)

    date_start = db.Column(db.DateTime, nullable=False)
    date_end = db.Column(db.DateTime, nullable=True)

    organized_by = db.Column(db.String(255), nullable=True)

    # "admission type": public / invitation-only / capacity-limited
    admission_type = db.Column(db.String(50), nullable=True)

    # Source scraping URL
    source_url = db.Column(db.String(2048), nullable=True)
    original_url = db.Column(db.String(2048), nullable=True)
    img_url = db.Column(db.String(2048), nullable=True)

    # Online / hybrid support
    is_online = db.Column(db.Boolean, default=False, nullable=False)
    online_url = db.Column(db.String(2048), nullable=True)

    # Relations
    place_id = db.Column(db.Integer, db.ForeignKey("places.id"), nullable=True)

    attachments = db.relationship(
        "EventAttachment",
        backref="event",
        cascade="all, delete-orphan",
        lazy=True
    )

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )


class AttachmentType(enum.Enum):

    EXTERNAL_LINK = "external_link"
    IMAGE = "image"
    FILE = "file"


class EventAttachment(db.Model):
    __tablename__ = "event_attachments"

    id = db.Column(db.Integer, primary_key=True)

    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False)

    type = db.Column(db.Enum(AttachmentType), nullable=False)

    # For FILE / IMAGE (local storage)
    file_path = db.Column(db.String(1024), nullable=True)
    filename = db.Column(db.String(255), nullable=True)
    mime_type = db.Column(db.String(128), nullable=True)

    # For EXTERNAL_LINK
    url = db.Column(db.String(2048), nullable=True)
    title = db.Column(db.String(255), nullable=True)
    alt_text = db.Column(db.String(2048), nullable=True)

    # Optional ordering (useful for gallery UI)
    position = db.Column(db.Integer, default=0)

    created_at = db.Column(db.DateTime, server_default=db.func.now())


