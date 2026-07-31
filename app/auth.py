from flask import Blueprint, request, jsonify, render_template, redirect, url_for
from app import db
from app.models.user import User
from app.models.auth_token import AuthToken

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if User.query.filter_by(username=username).first():
            return "❌ این نام کاربری وجود دارد.", 400

        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('auth.login'))

    # GET -> نمایش فرم
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            # ساختن توکن جدید
            token_str = AuthToken.generate_token()
            token = AuthToken(token=token_str, user_id=user.id, device_name="Dashboard")
            db.session.add(token)
            db.session.commit()
            # کاربر رو به صفحه‌ای که توکن رو نشون میده بفرستیم
            return render_template('token.html', token=token_str)
        else:
            return "❌ نام کاربری یا رمز اشتباه است.", 401

    return render_template('login.html')