from app import db
from datetime import datetime

class SensorData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(db.Integer, db.ForeignKey('device.id'))
    sensor_type = db.Column(db.String(50))   # نوع سنسور (temperature, humidity, light, gas, ...)
    value = db.Column(db.Float)              # مقدار عددی سنسور
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Sensor {self.sensor_type}: {self.value}>'