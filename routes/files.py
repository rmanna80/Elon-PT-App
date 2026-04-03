from flask import Blueprint, send_from_directory, abort, current_app
from flask_login import login_required, current_user
from models.session import PTSession

files = Blueprint('files', __name__)


@files.route('/download/<int:session_id>')
@login_required
def download(session_id):
    session = PTSession.query.get_or_404(session_id)

    # Students can only download their own session documents
    if current_user.is_student() and session.student_id != current_user.id:
        abort(403)

    if not session.file_path:
        abort(404)

    return send_from_directory(
        current_app.config['UPLOAD_FOLDER'],
        session.file_path,
        as_attachment=True,
        download_name=session.file_original_name or session.file_path
    )