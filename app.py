from flask import Flask, render_template, request, send_from_directory, redirect, url_for, flash
import os
import socket
from werkzeug.utils import secure_filename

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def human_size(size):
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0

import io
import threading
import random
import string
from flask import Response, session, send_file

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # Change this in production
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024 * 1024  # 100 GB max-size
app.config['UPLOAD_MAX_SIZE'] = 100 * 1024 * 1024 * 1024  # 100 GBwaitress-serve --host 0.0.0.0 --port 8000 app:appwaitress-serve --host 0.0.0.0 --port 8000 app:appwaitress-serve --host 0.0.0.0 --port 8000 app:app
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
LOCAL_IP = get_local_ip()
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# In-memory storage for file streams and codes
active_transfers = {}
transfer_locks = {}

@app.route('/')
def index():
    return render_template('index.html')

def generate_code(length=6):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

@app.route('/send')
def send_file():
    return render_template('send.html')




# New receive route for code-based download
@app.route('/receive', methods=['GET', 'POST'])
def receive_file():
    download_ready = False
    filename = None
    size = None
    code = None
    if request.method == 'POST':
        code = request.form.get('code', '').strip().upper()
        if code in active_transfers:
            download_ready = True
            filename = active_transfers[code]['filename']
            size = human_size(active_transfers[code]['size'])
        else:
            flash('Invalid or expired code!')
    return render_template('receive.html', download_ready=download_ready, filename=filename, size=size, code=code)


# Download by code (streams from memory)
@app.route('/download_by_code/<code>')
def download_by_code(code):
    code = code.strip().upper()
    if code not in active_transfers:
        return 'Invalid or expired code!', 404
    lock = transfer_locks.get(code)
    if lock:
        with lock:
            file_info = active_transfers.pop(code)
            transfer_locks.pop(code, None)
            return Response(
                generate_chunks(file_info['data']),
                mimetype='application/octet-stream',
                headers={
                    'Content-Disposition': f'attachment; filename={file_info["filename"]}'
                }
            )
    return 'File is being transferred or already downloaded.', 410


# The /share and /shared endpoints are deprecated and removed as file sharing is now direct and code-based.

if __name__ == '__main__':
    print(f"\nServer running at: http://{LOCAL_IP}:8000")
    print(f"You can access this server from other devices on your network using this address.\n")
    app.run(host='0.0.0.0', port=8000, debug=True)

def generate_chunks(data, chunk_size=1024*1024):
    """Yield file data in chunks (default 1MB)."""
    for i in range(0, len(data), chunk_size):
        yield data[i:i+chunk_size]
