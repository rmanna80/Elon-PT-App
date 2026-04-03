from extensions import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student')  # 'student', 'trainer', 'admin'
    is_approved = db.Column(db.Boolean, default=False, nullable=False)

    sessions_as_student = db.relationship('PTSession', foreign_keys='PTSession.student_id', backref='student', lazy=True)
    sessions_as_trainer = db.relationship('PTSession', foreign_keys='PTSession.trainer_id', backref='trainer', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def is_trainer(self):
        return self.role == 'trainer'

    def is_student(self):
        return self.role == 'student'

    def is_admin(self):
        return self.role == 'admin'

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'