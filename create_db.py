from app import create_app, db

app = create_app()
with app.app_context():
    db.drop_all()
    db.create_all()
    
    from app.models import Device
    dev = Device(name="ESP32_LivingRoom", esp_id="esp001", status="offline")
    db.session.add(dev)
    db.session.commit()
    
    print("✅ جداول با ساختار جدید ساخته شدند و دستگاه تستی اضافه شد.")