import os
import uuid
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from extensions import db
from models.session import PTSession
from models.user import User
from functools import wraps
from datetime import datetime, date as date_type

sessions = Blueprint('sessions', __name__)


# --- Decorator: trainer only ---
def trainer_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_trainer():
            flash('Only trainers can access this page.', 'danger')
            return redirect(url_for('calendar.view'))
        return f(*args, **kwargs)
    return decorated


def allowed_file(filename):
    allowed = current_app.config['ALLOWED_EXTENSIONS']
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed


def save_uploaded_file(file):
    original_name = file.filename
    ext = original_name.rsplit('.', 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    upload_folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)
    file.save(os.path.join(upload_folder, unique_name))
    return unique_name, original_name


# --- View a single session ---
@sessions.route('/session/<int:session_id>')
@login_required
def detail(session_id):
    session = db.session.get(PTSession, session_id)
    if session is None:
        flash('Session not found.', 'danger')
        return redirect(url_for('calendar.view'))

    if current_user.is_student() and session.student_id != current_user.id:
        flash('You do not have permission to view this session.', 'danger')
        return redirect(url_for('calendar.view'))

    return render_template('session_detail.html', session=session)


# --- Create a new session (trainer only) ---
@sessions.route('/session/new', methods=['GET', 'POST'])
@login_required
@trainer_required
def new():
    students = User.query.filter_by(role='student').all()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        date_str = request.form.get('date', '')
        notes = request.form.get('notes', '').strip()
        student_id = request.form.get('student_id')

        if not title or not date_str or not student_id:
            flash('Title, date, and student are required.', 'danger')
            return render_template('session_form.html', students=students, session=None)

        try:
            session_date = datetime.strptime(date_str, '%Y-%m-%dT%H:%M')
        except ValueError:
            flash('Invalid date format.', 'danger')
            return render_template('session_form.html', students=students, session=None)

        new_session = PTSession(
            title=title,
            date=session_date,
            notes=notes if notes else None,
            student_id=int(student_id),
            trainer_id=current_user.id,
        )

        file = request.files.get('document')
        if file and file.filename:
            if allowed_file(file.filename):
                unique_name, original_name = save_uploaded_file(file)
                new_session.file_path = unique_name
                new_session.file_original_name = original_name
            else:
                flash('File type not allowed.', 'warning')

        db.session.add(new_session)
        db.session.commit()
        flash(f'Session "{title}" created successfully!', 'success')
        return redirect(url_for('sessions.detail', session_id=new_session.id))

    return render_template('session_form.html', students=students, session=None)


# --- Upload / replace document ---
@sessions.route('/session/<int:session_id>/upload', methods=['POST'])
@login_required
@trainer_required
def upload_document(session_id):
    session = db.session.get(PTSession, session_id)
    if session is None:
        flash('Session not found.', 'danger')
        return redirect(url_for('calendar.view'))

    file = request.files.get('document')
    if not file or not file.filename:
        flash('No file selected.', 'warning')
        return redirect(url_for('sessions.detail', session_id=session_id))

    if not allowed_file(file.filename):
        flash('File type not allowed.', 'danger')
        return redirect(url_for('sessions.detail', session_id=session_id))

    if session.file_path:
        old_path = os.path.join(current_app.config['UPLOAD_FOLDER'], session.file_path)
        if os.path.exists(old_path):
            os.remove(old_path)

    unique_name, original_name = save_uploaded_file(file)
    session.file_path = unique_name
    session.file_original_name = original_name
    db.session.commit()

    flash('Document uploaded successfully!', 'success')
    return redirect(url_for('sessions.detail', session_id=session_id))


# --- Edit session details (trainer only) ---
@sessions.route('/session/<int:session_id>/edit', methods=['GET', 'POST'])
@login_required
@trainer_required
def edit(session_id):
    session = db.session.get(PTSession, session_id)
    if session is None:
        flash('Session not found.', 'danger')
        return redirect(url_for('calendar.view'))

    students = User.query.filter_by(role='student').all()

    if request.method == 'POST':
        session.title = request.form.get('title', '').strip()
        session.notes = request.form.get('notes', '').strip() or None
        date_str = request.form.get('date', '')

        try:
            session.date = datetime.strptime(date_str, '%Y-%m-%dT%H:%M')
        except ValueError:
            flash('Invalid date format.', 'danger')
            return render_template('session_form.html', session=session, students=students)

        db.session.commit()
        flash('Session updated.', 'success')
        return redirect(url_for('sessions.detail', session_id=session.id))

    return render_template('session_form.html', session=session, students=students)

# --- Delete document from session (trainer only) ---
@sessions.route('/session/<int:session_id>/delete_document', methods=['POST'])
@login_required
@trainer_required
def delete_document(session_id):
    session = db.session.get(PTSession, session_id)
    if session is None:
        flash('Session not found.', 'danger')
        return redirect(url_for('calendar.view'))

    if not session.file_path:
        flash('No document to delete.', 'warning')
        return redirect(url_for('sessions.detail', session_id=session_id))

    # Delete the file from disk
    file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], session.file_path)
    if os.path.exists(file_path):
        os.remove(file_path)

    # Clear from database
    session.file_path = None
    session.file_original_name = None
    db.session.commit()

    flash('Document deleted successfully.', 'success')
    return redirect(url_for('sessions.detail', session_id=session_id))