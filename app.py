from common import create_app, db
from models import Event, Place, Sector

from flask import render_template
from flask_admin import Admin
from flask_admin.theme import Bootstrap4Theme
from flask_admin.contrib.sqla import ModelView

app = create_app()

admin = Admin(app, theme=Bootstrap4Theme(swatch='sandstone'))


class EventAdminView(ModelView):
    column_list = ['title', 'date_start', 'source_url']


admin.add_view(EventAdminView(Event, db.session))
admin.add_view(ModelView(Place, db.session))
admin.add_view(ModelView(Sector, db.session))


@app.route("/")
def index():
    events = Event.query.all()
    return render_template("index.html", events=events)

