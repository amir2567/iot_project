from flask import Blueprint, render_template

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
def index():
    # فقط قالب را برگردان، پر کردن جدول با جاوااسکریپت انجام می‌شود
    return render_template('dashboard.html')