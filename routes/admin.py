from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models.user import User
from functools import wraps

admin = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_admin():
            flash('Admin access only.', 'danger')
            return redirect(url_for('calendar.view'))
        return f(*args, **kwargs)
    return decorated


@admin.route('/admin/users')
@login_required
@admin_required
def users():
    pending_trainers = User.query.filter_by(role='trainer', is_approved=False).all()
    approved_trainers = User.query.filter_by(role='trainer', is_approved=True).all()
    students = User.query.filter_by(role='student').all()
    return render_template('admin_users.html',
                           pending_trainers=pending_trainers,
                           approved_trainers=approved_trainers,
                           students=students)


@admin.route('/admin/approve/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def approve_user(user_id):
    user = db.session.get(User, user_id)
    if user:
        user.is_approved = True
        db.session.commit()
        flash(f'{user.username} has been approved.', 'success')
    return redirect(url_for('admin.users'))


@admin.route('/admin/reject/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def reject_user(user_id):
    user = db.session.get(User, user_id)
    if user:
        db.session.delete(user)
        db.session.commit()
        flash('Account rejected and removed.', 'info')
    return redirect(url_for('admin.users'))