from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import numpy as np
from resemblyzer import VoiceEncoder, preprocess_wav
from datetime import datetime
import csv

app = Flask(__name__)
CORS(app)

EMBED_DIR = 'embeddings'
ATTEND_FILE = 'attendance.csv'
THRESHOLD = float(os.environ.get('SIM_THRESHOLD', 0.75))
os.makedirs(EMBED_DIR, exist_ok=True)

# Initialize encoder once
encoder = VoiceEncoder()

def save_embedding(usn, emb):
    path = os.path.join(EMBED_DIR, f"{usn}.npy")
    np.save(path, emb)

def load_embedding(usn):
    path = os.path.join(EMBED_DIR, f"{usn}.npy")
    if not os.path.exists(path):
        return None
    return np.load(path)

def mark_attendance_row(usn, name, status, similarity):
    now = datetime.utcnow().isoformat()
    header_needed = not os.path.exists(ATTEND_FILE)
    with open(ATTEND_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        if header_needed:
            writer.writerow(['timestamp','usn','name','status','similarity'])
        writer.writerow([now, usn, name, status, similarity])

@app.route('/enroll', methods=['POST'])
def enroll():
    if 'file' not in request.files or 'usn' not in request.form:
        return jsonify({'ok': False, 'error': 'file and usn required'}), 400
    f = request.files['file']
    usn = request.form['usn'].strip()
    name = request.form.get('name', '')
    tmp_path = f'tmp_{usn}.wav'
    f.save(tmp_path)
    try:
        wav = preprocess_wav(tmp_path)
        emb = encoder.embed_utterance(wav)
        save_embedding(usn, emb)
        os.remove(tmp_path)
        return jsonify({'ok': True, 'usn': usn, 'name': name})
    except Exception as e:
        if os.path.exists(tmp_path): os.remove(tmp_path)
        return jsonify({'ok': False, 'error': str(e)}), 500

@app.route('/verify', methods=['POST'])
def verify():
    if 'file' not in request.files or 'usn' not in request.form:
        return jsonify({'ok': False, 'error': 'file and usn required'}), 400
    f = request.files['file']
    claimed_usn = request.form['usn'].strip()
    tmp_path = f'tmp_verify.wav'
    f.save(tmp_path)
    try:
        wav = preprocess_wav(tmp_path)
        emb = encoder.embed_utterance(wav)
        stored = load_embedding(claimed_usn)
        os.remove(tmp_path)
        if stored is None:
            return jsonify({'ok': False, 'error': 'No enrollment for this USN'}), 404
        sim = float(np.dot(emb, stored) / (np.linalg.norm(emb) * np.linalg.norm(stored)))
        accepted = sim >= THRESHOLD
        status = 'present' if accepted else 'rejected'
        mark_attendance_row(claimed_usn, '', status, sim)
        return jsonify({'ok': True, 'usn': claimed_usn, 'similarity': sim, 'accepted': accepted})
    except Exception as e:
        if os.path.exists(tmp_path): os.remove(tmp_path)
        return jsonify({'ok': False, 'error': str(e)}), 500

@app.route('/mark_attendance', methods=['POST'])
def mark_attendance():
    usn = request.form.get('usn')
    name = request.form.get('name','')
    status = request.form.get('status','present')
    similarity = request.form.get('similarity','')
    mark_attendance_row(usn, name, status, similarity)
    return jsonify({'ok':True})

@app.route('/attendance', methods=['GET'])
def attendance_list():
    if not os.path.exists(ATTEND_FILE):
        return jsonify({'ok':True, 'attendance':[]})
    rows = []
    with open(ATTEND_FILE,'r') as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)
    return jsonify({'ok':True, 'attendance': rows})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT',5001)), debug=True)
