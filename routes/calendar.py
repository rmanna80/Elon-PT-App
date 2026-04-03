from flask import Blueprint, render_template, jsonify, redirect, url_for
from flask_login import login_required, current_user
from models.session import PTSession

calendar = Blueprint('calendar', __name__)


@calendar.route('/')
@login_required
def index():
    return redirect(url_for('calendar.view'))


@calendar.route('/calendar')
@login_required
def view():
    return render_template('calendar.html')


@calendar.route('/api/sessions')
@login_required
def api_sessions():
    """
    Returns all sessions for the logged-in user as JSON for FullCalendar.
    - Students see their own sessions.
    - Trainers see all sessions they created.
    """
    if current_user.is_student():
        sessions = PTSession.query.filter_by(student_id=current_user.id).all()
    else:
        sessions = PTSession.query.filter_by(trainer_id=current_user.id).all()

    return jsonify([s.to_calendar_dict() for s in sessions])