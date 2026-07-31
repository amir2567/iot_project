from app import create_app, db
from app.models import Device

app = create_app()
with app.app_context():
    # پاک کردن دستگاه‌های قبلی (اختیاری)
    db.drop_all()
    db.create_all()

    # ساختن یک Device نمونه
    dev = Device(name="ESP32_LivingRoom", esp_id="esp001", status="offline")
    db.session.add(dev)
    db.session.commit()
    print("Device created with id:", dev.id)