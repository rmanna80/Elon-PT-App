from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from extensions import db
from models.user import User
from models.session import PTSession
from functools import wraps

trainer_bp = Blueprint('trainer', __name__)


def trainer_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_trainer():
            flash('Trainer access only.', 'danger')
            return redirect(url_for('calendar.view'))
        return f(*args, **kwargs)
    return decorated


@trainer_bp.route('/trainer/patients')
@login_required
@trainer_required
def patients():
    # Get all students who have at least one session with this trainer
    students_with_sessions = db.session.query(User).join(
        PTSession, PTSession.student_id == User.id
    ).filter(
        PTSession.trainer_id == current_user.id
    ).distinct().all()

    # Also include manually added students (all students for now)
    all_students = User.query.filter_by(role='student', is_approved=True).all()

    # Merge both lists without duplicates
    seen_ids = {s.id for s in students_with_sessions}
    for s in all_students:
        if s.id not in seen_ids:
            students_with_sessions.append(s)
            seen_ids.add(s.id)

    # Build summary data per student
    patient_data = []
    for student in students_with_sessions:
        from datetime import datetime
        sessions = PTSession.query.filter_by(
            student_id=student.id,
            trainer_id=current_user.id
        ).order_by(PTSession.date).all()

        past = [s for s in sessions if s.is_past()]
        upcoming = [s for s in sessions if s.is_upcoming()]

        patient_data.append({
            'student': student,
            'total_sessions': len(sessions),
            'last_session': past[-1].date if past else None,
            'next_session': upcoming[0].date if upcoming else None,
            'sessions': sessions,
        })

    return render_template('patients.html', patient_data=patient_data)


@trainer_bp.route('/trainer/add_student', methods=['GET', 'POST'])
@login_required
@trainer_required
def add_student():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not email.endswith('@elon.edu'):
            flash('Student must have an @elon.edu email.', 'danger')
            return render_template('add_student.html')

        if User.query.filter_by(email=email).first():
            flash('A user with that email already exists.', 'warning')
            return render_template('add_student.html')

        student = User(
            username=username,
            email=email,
            role='student',
            is_approved=True
        )
        student.set_password(password)
        db.session.add(student)
        db.session.commit()
        flash(f'Student {username} added successfully!', 'success')
        return redirect(url_for('trainer.patients'))

    return render_template('add_student.html')


@trainer_bp.route('/trainer/patient/<int:student_id>')
@login_required
@trainer_required
def student_sessions(student_id):
    student = db.session.get(User, student_id)
    if not student:
        flash('Student not found.', 'danger')
        return redirect(url_for('trainer.patients'))

    sessions = PTSession.query.filter_by(
        student_id=student_id,
        trainer_id=current_user.id
    ).order_by(PTSession.date.desc()).all()

    return render_template('student_sessions.html', student=student, sessions=sessions)