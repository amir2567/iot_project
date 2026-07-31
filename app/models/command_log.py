from app import db
from datetime import datetime

class CommandLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(db.Integer, db.ForeignKey('device.id'))
    action = db.Column(db.String(50))
    status = db.Column(db.String(20), default="pending")  # pending, sent, executed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Command {self.action} -> {self.status}>'