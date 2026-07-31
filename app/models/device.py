from app import db

class Device(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100))

    esp_id = db.Column(db.String(100), unique=True)

    last_seen = db.Column(db.DateTime)

    status = db.Column(db.String(20))