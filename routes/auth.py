from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from extensions import db
from models.user import User

auth = Blueprint('auth', __name__)


@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('calendar.view'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash('Invalid email or password.', 'danger')
            return render_template('login.html')

        if not user.is_approved:
            flash('Your account is pending admin approval. Please check back soon.', 'warning')
            return render_template('login.html')

        login_user(user, remember=bool(remember))
        next_page = request.args.get('next')
        return redirect(next_page or url_for('calendar.view'))

    return render_template('login.html')


@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('calendar.view'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')
        role = request.form.get('role', 'student')

        # Validate @elon.edu email
        if not email.endswith('@elon.edu'):
            flash('You must use an @elon.edu email address to register.', 'danger')
            return render_template('register.html')

        # Validate role choice
        if role not in ('student', 'trainer'):
            flash('Invalid role selected.', 'danger')
            return render_template('register.html')

        # Check passwords match
        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('register.html')

        # Check for duplicates
        if User.query.filter_by(email=email).first():
            flash('An account with that email already exists.', 'danger')
            return render_template('register.html')

        if User.query.filter_by(username=username).first():
            flash('That username is already taken.', 'danger')
            return render_template('register.html')

        # Students are auto-approved, trainers need admin approval
        approved = True if role == 'student' else False

        new_user = User(
            username=username,
            email=email,
            role=role,
            is_approved=approved
        )
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        if role == 'trainer':
            flash('Account created! Your trainer account is pending admin approval. You will be able to log in once approved.', 'info')
        else:
            flash('Account created! You can now log in.', 'success')

        return redirect(url_for('auth.login'))

    return render_template('register.html')


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))