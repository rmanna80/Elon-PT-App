from extensions import db
from datetime import datetime, date as date_type


class PTSession(db.Model):
    __tablename__ = 'pt_sessions'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    notes = db.Column(db.Text, nullable=True)           # Trainer's written notes
    file_path = db.Column(db.String(256), nullable=True)  # Path to uploaded document
    file_original_name = db.Column(db.String(256), nullable=True)  # Original filename shown to user

    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    trainer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def is_past(self):
        return self.date < date_type.today()

    def is_today(self):
        return self.date == date_type.today()

    def is_upcoming(self):
        return self.date > date_type.today()

    def has_document(self):
        return self.file_path is not None
    
    def is_past(self):
        return self.date < datetime.now()

    def is_today(self):
        return self.date.date() == date_type.today()

    def is_upcoming(self):
        return self.date > datetime.now()

    def status(self):
        """Returns a status string used for calendar color coding."""
        if self.is_upcoming():
            return 'upcoming'        # Blue  - scheduled future session
        elif self.has_document():
            return 'complete'        # Green - past session with doc uploaded
        else:
            return 'pending'         # Yellow - past session, doc not yet uploaded

    def to_calendar_dict(self):
        """Returns a dict formatted for FullCalendar.js."""
        color_map = {
            'upcoming': '#3B82F6',   # blue
            'complete': '#22C55E',   # green
            'pending':  '#F59E0B',   # amber
        }
        s = self.status()
        return {
            'id': self.id,
            'title': self.title,
            'start': self.date.isoformat(),
            'color': color_map[s],
            'url': f'/session/{self.id}',
            'extendedProps': {
                'status': s,
                'hasDocument': self.has_document(),
            }
        }
    
    def to_calendar_dict(self):
        color_map = {
            'upcoming': '#3B82F6',
            'complete': '#22C55E',
            'pending':  '#F59E0B',
        }
        s = self.status()
        return {
            'id': self.id,
            'title': self.title,
            'start': self.date.isoformat(),  # now includes time automatically
            'color': color_map[s],
            'url': f'/session/{self.id}',
            'extendedProps': {
                'status': s,
                'hasDocument': self.has_document(),
            }
        }

    def __repr__(self):
        return f'<PTSession {self.title} on {self.date}>'