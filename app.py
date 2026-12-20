from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from pathlib import Path
import uuid

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100 MB per upload
UPLOAD_DIR = Path(__file__).parent / 'uploads'
UPLOAD_DIR.mkdir(exist_ok=True)
ALLOWED = {'.mp3', '.wav', '.ogg', '.m4a', '.flac', '.aac', '.webm'}

tracks = []

@app.get('/')
def home():
    return render_template('index.html')

@app.get('/api/tracks')
def get_tracks():
    return jsonify(tracks)

@app.post('/api/upload')
def upload_track():
    file = request.files.get('audio')
    if not file or not file.filename:
        return jsonify(error='Choose an audio file first.'), 400
    safe_name = secure_filename(file.filename)
    if Path(safe_name).suffix.lower() not in ALLOWED:
        return jsonify(error='That file type is not supported.'), 415
    stored_name = f'{uuid.uuid4().hex}_{safe_name}'
    file.save(UPLOAD_DIR / stored_name)
    track = {'id': uuid.uuid4().hex, 'title': Path(safe_name).stem, 'filename': safe_name, 'url': f'/audio/{stored_name}'}
    tracks.append(track)
    return jsonify(track), 201

@app.get('/audio/<path:filename>')
def audio_file(filename):
    from flask import send_from_directory
    return send_from_directory(UPLOAD_DIR, filename, conditional=True)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
