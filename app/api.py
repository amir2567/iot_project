from flask import Blueprint, request, jsonify
from app.models.device import Device
from app.models.sensor_data import SensorData
from app.models.command_log import CommandLog
from app.models.auth_token import AuthToken
from app import db
from sqlalchemy import desc
from datetime import datetime

api_bp = Blueprint('api', __name__, url_prefix='/api')


# ========== دریافت لیست دستگاه‌ها با آخرین داده‌های سنسور ==========
@api_bp.route('/devices', methods=['GET'])
def get_devices():
    devices = Device.query.all()
    result = []
    for device in devices:
        sensor_types = ['temperature', 'humidity', 'light']
        last_sensors = {}
        for st in sensor_types:
            last = SensorData.query.filter_by(device_id=device.id, sensor_type=st)\
                                   .order_by(desc(SensorData.created_at))\
                                   .first()
            if last:
                last_sensors[st] = last.value

        result.append({
            'id': device.id,
            'name': device.name,
            'esp_id': device.esp_id,
            'status': device.status,
            'last_seen': device.last_seen.isoformat() if device.last_seen else None,
            'last_sensors': last_sensors
        })
    return jsonify(result), 200


# ========== دریافت داده‌های سنسور (POST) ==========
@api_bp.route('/devices/<int:device_id>/data', methods=['POST'])
def receive_data(device_id):
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({'error': 'توکن نامعتبر'}), 401

    token = auth_header.split(' ')[1]
    token_record = AuthToken.query.filter_by(token=token).first()
    if not token_record:
        return jsonify({'error': 'توکن نامعتبر'}), 401

    device = Device.query.get(device_id)
    if not device:
        return jsonify({'error': 'دستگاه یافت نشد'}), 404

    data = request.get_json()
    if not data or 'sensor_type' not in data or 'value' not in data:
        return jsonify({'error': 'داده‌های ناقص'}), 400

    sensor = SensorData(
        device_id=device_id,
        sensor_type=data['sensor_type'],
        value=float(data['value'])
    )
    db.session.add(sensor)

    device.last_seen = datetime.now()
    device.status = 'active'
    db.session.commit()

    return jsonify({'message': 'داده ذخیره شد'}), 201


# ========== دریافت فرمان‌های pending ==========
@api_bp.route('/devices/<int:device_id>/pending_commands', methods=['GET'])
def get_pending_commands(device_id):
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({'error': 'توکن نامعتبر'}), 401

    token = auth_header.split(' ')[1]
    token_record = AuthToken.query.filter_by(token=token).first()
    if not token_record:
        return jsonify({'error': 'توکن نامعتبر'}), 401

    device = Device.query.get(device_id)
    if not device:
        return jsonify({'error': 'دستگاه یافت نشد'}), 404

    commands = CommandLog.query.filter_by(device_id=device_id, status='pending')\
                               .order_by(CommandLog.created_at).all()

    result = []
    for cmd in commands:
        result.append({
            'id': cmd.id,
            'action': cmd.action,
            'created_at': cmd.created_at.isoformat() if cmd.created_at else None
        })

    return jsonify(result), 200


# ========== تأیید اجرای فرمان ==========
@api_bp.route('/commands/<int:command_id>/acknowledge', methods=['POST'])
def acknowledge_command(command_id):
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({'error': 'توکن نامعتبر'}), 401

    token = auth_header.split(' ')[1]
    token_record = AuthToken.query.filter_by(token=token).first()
    if not token_record:
        return jsonify({'error': 'توکن نامعتبر'}), 401

    command = CommandLog.query.get(command_id)
    if not command:
        return jsonify({'error': 'فرمان یافت نشد'}), 404

    command.status = 'executed'
    db.session.commit()

    return jsonify({'message': 'فرمان تأیید شد'}), 200


# ========== ارسال فرمان به دستگاه ==========
@api_bp.route('/devices/<int:device_id>/command', methods=['POST'])
def send_command(device_id):
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({'error': 'توکن نامعتبر'}), 401

    token = auth_header.split(' ')[1]
    token_record = AuthToken.query.filter_by(token=token).first()
    if not token_record:
        return jsonify({'error': 'توکن نامعتبر'}), 401

    device = Device.query.get(device_id)
    if not device:
        return jsonify({'error': 'دستگاه یافت نشد'}), 404

    data = request.get_json()
    if not data or 'action' not in data:
        return jsonify({'error': 'داده‌های ناقص'}), 400

    action = data['action']
    valid_actions = ['led_on', 'led_off', 'relay_on', 'relay_off']
    if action not in valid_actions:
        return jsonify({'error': 'فرمان نامعتبر'}), 400

    command = CommandLog(
        device_id=device_id,
        action=action,
        status='pending'
    )
    db.session.add(command)
    db.session.commit()

    return jsonify({
        'message': 'فرمان ارسال شد',
        'command_id': command.id
    }), 201


# ========== دریافت تاریخچه سنسور برای نمودار ==========
@api_bp.route('/devices/<int:device_id>/sensor_data', methods=['GET'])
def get_sensor_history(device_id):
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({'error': 'توکن نامعتبر'}), 401

    token = auth_header.split(' ')[1]
    token_record = AuthToken.query.filter_by(token=token).first()
    if not token_record:
        return jsonify({'error': 'توکن نامعتبر'}), 401

    device = Device.query.get(device_id)
    if not device:
        return jsonify({'error': 'دستگاه یافت نشد'}), 404

    limit = request.args.get('limit', default=20, type=int)
    if limit > 100:
        limit = 100

    data = SensorData.query.filter_by(device_id=device_id)\
                           .order_by(desc(SensorData.created_at))\
                           .limit(limit)\
                           .all()

    result = []
    for d in reversed(data):
        result.append({
            'timestamp': d.created_at.isoformat() if d.created_at else None,
            'sensor_type': d.sensor_type,
            'value': d.value
        })

    return jsonify({
        'device_id': device_id,
        'device_name': device.name,
        'data': result
    }), 200


# ========== دریافت تاریخچه فرمان‌ها (برای ترمینال) ==========
@api_bp.route('/commands/history', methods=['GET'])
def get_command_history():
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({'error': 'توکن نامعتبر'}), 401

    token = auth_header.split(' ')[1]
    token_record = AuthToken.query.filter_by(token=token).first()
    if not token_record:
        return jsonify({'error': 'توکن نامعتبر'}), 401

    limit = request.args.get('limit', default=20, type=int)
    if limit > 50:
        limit = 50

    commands = CommandLog.query.order_by(CommandLog.created_at.desc()).limit(limit).all()

    result = []
    for cmd in commands:
        device = Device.query.get(cmd.device_id)
        result.append({
            'id': cmd.id,
            'device_name': device.name if device else 'Unknown',
            'action': cmd.action,
            'status': cmd.status,
            'created_at': cmd.created_at.isoformat() if cmd.created_at else None
        })

    return jsonify(result), 200