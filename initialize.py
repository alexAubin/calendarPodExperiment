from datetime import datetime, timedelta
import json
from common import create_app, db
from models import Event, Place, Sector

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()

    events = json.load(open("scraping/sf.json"))

    addresses = {e["address"] for e in events}

    place_per_address = {}

    for address in addresses:
        name = address.split(",")[0].strip()
        p = Place(name=name, address=address)
        place_per_address[address] = p
        db.session.add(p)

    for event in events:

        date = datetime.strptime(f"{event['date']} {event['time']}", "%d/%m/%Y %H:%M")

        db.session.add(
            Event(
                title=event["title"],
                description=event["description"],
                date_start=date,
                date_end=date + timedelta(hours=4),
                place_id=place_per_address[event["address"]].id,
                source_url=event["source"],
                original_url=event["orig_source_url"],
                img_url=event["img_url"],
            )
        )

    db.session.commit()
