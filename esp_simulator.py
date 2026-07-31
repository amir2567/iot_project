import requests
import time
import random

# تنظیمات
TOKEN = "092cb2c6103772a7a1ee1ee3704c9ae0f3ae52100ec83920a3d37a7aa506d6ba"
DEVICE_ID = 1
BASE_URL = "http://localhost:5000/api"

headers = {"Authorization": f"Bearer {TOKEN}"}

# لیست سنسورهای مختلف برای شبیه‌سازی
SENSORS = [
    {"type": "temperature", "min": 20, "max": 35, "unit": "°C"},
    {"type": "humidity", "min": 30, "max": 80, "unit": "%"},
    {"type": "light", "min": 0, "max": 1000, "unit": "lux"},
    {"type": "gas", "min": 100, "max": 500, "unit": "ppm"},
    {"type": "motion", "min": 0, "max": 1, "unit": "binary"},
]

print("🤖 شبیه‌ساز ESP شروع به کار کرد...\n")

while True:
    # انتخاب تصادفی یک سنسور
    sensor = random.choice(SENSORS)
    value = round(random.uniform(sensor["min"], sensor["max"]), 2)

    # ارسال داده
    data = {"sensor_type": sensor["type"], "value": value}
    try:
        resp = requests.post(f"{BASE_URL}/devices/{DEVICE_ID}/data", json=data, headers=headers)
        print(f"📤 ارسال: {data} ➜ {resp.status_code}")
    except Exception as e:
        print(f"❌ خطا در ارسال: {e}")

    # بررسی فرمان‌های pending
    try:
        resp = requests.get(f"{BASE_URL}/devices/{DEVICE_ID}/pending_commands", headers=headers)
        if resp.status_code == 200:
            commands = resp.json()
            for cmd in commands:
                print(f"📥 فرمان دریافت شد: {cmd['action']}")
                # اجرای فرمان (شبیه‌سازی)
                if "led" in cmd['action'].lower():
                    if "on" in cmd['action'].lower():
                        print("💡 LED روشن شد")
                    elif "off" in cmd['action'].lower():
                        print("💡 LED خاموش شد")
                elif "relay" in cmd['action'].lower():
                    if "on" in cmd['action'].lower():
                        print("⚡ رله فعال شد")
                    elif "off" in cmd['action'].lower():
                        print("⚡ رله غیرفعال شد")
                
                # تأیید اجرای فرمان
                requests.post(f"{BASE_URL}/commands/{cmd['id']}/acknowledge", headers=headers)
                print(f"✅ فرمان {cmd['id']} تأیید شد")
    except Exception as e:
        print(f"❌ خطا در دریافت فرمان: {e}")

    print("-" * 40)
    time.sleep(10)  # هر ۱۰ ثانیه