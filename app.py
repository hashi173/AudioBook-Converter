from flask import Flask, render_template, request, jsonify, send_file, send_from_directory
import os
import uuid
import zipfile
import shutil
from pathlib import Path
from werkzeug.utils import secure_filename

from utils.ebook_parser import EbookParser
from utils.tts_engine import TTSEngine
from utils.youtube_dl import YouTubeDownloader

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ebook-audiobook-secret-2024'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

current_output_folder = None


def validate_output_path(custom_path):
    """Validate and normalize output path"""
    if not custom_path or not custom_path.strip():
        return None
    
    try:
        # Normalize path
        path = Path(custom_path).resolve()
        
        # Security: prevent path traversal
        # Check if path is absolute and valid
        if not path.is_absolute():
            return None
        
        # On Windows, check if it's a valid drive
        if os.name == 'nt':
            if not path.drive:
                return None
        
        # Create directory if it doesn't exist
        path.mkdir(parents=True, exist_ok=True)
        
        # Test write permission
        test_file = path / '.write_test'
        try:
            test_file.touch()
            test_file.unlink()
        except:
            return None
        
        return str(path)
    except Exception as e:
        print(f"Path validation error: {e}")
        return None


def cleanup_upload_file(file_path):
    """Safely delete uploaded file"""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"   Cleaned up: {os.path.basename(file_path)}")
    except Exception as e:
        print(f"   Warning: Could not delete {file_path}: {e}")


def cleanup_old_sessions(max_age_hours=24):
    """Clean up old session folders"""
    import time
    try:
        current_time = time.time()
        for folder in os.listdir(app.config['OUTPUT_FOLDER']):
            folder_path = os.path.join(app.config['OUTPUT_FOLDER'], folder)
            if os.path.isdir(folder_path):
                folder_age = current_time - os.path.getmtime(folder_path)
                if folder_age > max_age_hours * 3600:
                    shutil.rmtree(folder_path, ignore_errors=True)
                    print(f"   Cleaned old session: {folder}")
    except Exception as e:
        print(f"   Warning: Cleanup error: {e}")


@app.route('/')
def index():
    cleanup_old_sessions()
    return render_template('index.html')


@app.route('/convert', methods=['POST'])
def convert_ebook():
    global current_output_folder

    if 'file' not in request.files:
        return jsonify({'success': False, 'error': 'Khong tim thay file'})

    file = request.files['file']
    if file.filename == '': 
        return jsonify({'success': False, 'error': 'Chua chon file'})

    voice = request.form.get('voice', 'vi-VN-HoaiMyNeural')
    speed = float(request.form.get('speed', 1.0))
    custom_output = request.form.get('output_folder', '').strip()

    session_id = str(uuid.uuid4())[:8]
    filename = secure_filename(file.filename)
    upload_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{session_id}_{filename}")
    file.save(upload_path)

    print(f"\n{'='*50}")
    print(f"File: {filename}")
    print(f"Session: {session_id}")

    # Determine output folder
    if custom_output:
        validated_path = validate_output_path(custom_output)
        if validated_path:
            # Create session subfolder in custom path
            book_name = os.path.splitext(filename)[0][:30]
            current_output_folder = os.path.join(validated_path, f"{book_name}_{session_id}")
            os.makedirs(current_output_folder, exist_ok=True)
            print(f"Custom output: {current_output_folder}")
        else:
            cleanup_upload_file(upload_path)
            return jsonify({
                'success': False,
                'error': 'Đường dẫn không hợp lệ hoặc không có quyền ghi!'
            })
    else:
        current_output_folder = os.path.join(app.config['OUTPUT_FOLDER'], session_id)
        os.makedirs(current_output_folder, exist_ok=True)

    try:
        print("Parsing ebook...")
        parser = EbookParser(upload_path)
        chapters = parser.parse()

        print(f"Found {len(chapters)} chapters (after filtering TOC)")

        if not chapters:
            cleanup_upload_file(upload_path)
            return jsonify({
                'success': False,
                'error': 'Khong tim thay noi dung trong file.'
            })

        rate = TTSEngine.parse_rate(speed)
        tts = TTSEngine(voice=voice, rate=rate)

        output_files = tts.convert_chapters(chapters, current_output_folder)

        cleanup_upload_file(upload_path)

        if not output_files: 
            return jsonify({
                'success': False,
                'error': 'Khong the chuyen doi. Vui long thu lai.'
            })

        print(f"{'='*50}\n")

        response = {
            'success': True,
            'files': output_files,
            'total_chapters': len(chapters),
            'converted': len(output_files),
            'session_id': session_id
        }
        
        # Include output path if custom folder was used
        if custom_output:
            response['output_path'] = current_output_folder
        
        return jsonify(response)

    except Exception as e: 
        import traceback
        traceback.print_exc()
        cleanup_upload_file(upload_path)
        return jsonify({
            'success': False,
            'error': str(e)
        })


@app.route('/youtube', methods=['POST'])
def download_youtube():
    global current_output_folder

    data = request.get_json()
    url = data.get('url', '').strip()
    custom_output = data.get('output_folder', '').strip()

    if not url: 
        return jsonify({'success': False, 'error': 'Vui long nhap link YouTube'})

    if not YouTubeDownloader.validate_url(url):
        return jsonify({'success': False, 'error': 'Link YouTube khong hop le'})

    session_id = str(uuid.uuid4())[:8]
    
    # Determine output folder
    if custom_output:
        validated_path = validate_output_path(custom_output)
        if validated_path:
            current_output_folder = os.path.join(validated_path, f"youtube_{session_id}")
            os.makedirs(current_output_folder, exist_ok=True)
            print(f"Custom output: {current_output_folder}")
        else:
            return jsonify({
                'success': False,
                'error': 'Đường dẫn không hợp lệ hoặc không có quyền ghi!'
            })
    else:
        current_output_folder = os.path.join(app.config['OUTPUT_FOLDER'], session_id)
        os.makedirs(current_output_folder, exist_ok=True)

    print(f"\n{'='*50}")
    print(f"YouTube: {url}")
    print(f"Session: {session_id}")

    downloader = YouTubeDownloader(current_output_folder)
    result = downloader.download(url)
    
    # Add output path to result if custom folder was used
    if custom_output and result.get('success'):
        result['output_path'] = current_output_folder

    print(f"{'='*50}\n")

    return jsonify(result)


@app.route('/download/<filename>')
def download_file(filename):
    global current_output_folder

    if current_output_folder: 
        file_path = os.path.join(current_output_folder, filename)
        if os.path.exists(file_path):
            return send_from_directory(
                current_output_folder,
                filename,
                as_attachment=True
            )

    for folder in os.listdir(app.config['OUTPUT_FOLDER']):
        folder_path = os.path.join(app.config['OUTPUT_FOLDER'], folder)
        if os.path.isdir(folder_path):
            file_path = os.path.join(folder_path, filename)
            if os.path.exists(file_path):
                return send_from_directory(
                    folder_path,
                    filename,
                    as_attachment=True
                )

    return jsonify({'error': 'File khong ton tai'}), 404


@app.route('/download-all')
def download_all():
    global current_output_folder

    if not current_output_folder or not os.path.exists(current_output_folder):
        return jsonify({'error': 'Khong co file de tai'}), 404

    mp3_files = [f for f in os.listdir(current_output_folder) if f.endswith('.mp3')]

    if not mp3_files:
        return jsonify({'error': 'Khong tim thay file MP3'}), 404

    zip_name = f'audiobook_{os.path.basename(current_output_folder)}.zip'
    zip_path = os.path.join(app.config['OUTPUT_FOLDER'], zip_name)

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for mp3 in sorted(mp3_files):
            file_path = os.path.join(current_output_folder, mp3)
            zipf.write(file_path, mp3)

    return send_file(zip_path, as_attachment=True, download_name='audiobook.zip')


if __name__ == '__main__':
    print("\n" + "="*50)
    print("AudioBook Converter")
    print("="*50)
    print("URL: http://localhost:5000")
    print("Stop: Ctrl+C")
    print("="*50 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)