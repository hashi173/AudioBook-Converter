import yt_dlp
import os
import re
from urllib.parse import urlparse, parse_qs


class YouTubeDownloader:
    def __init__(self, output_dir):
        self.output_dir = output_dir

    def download(self, url, progress_callback=None):
        """Download YouTube video as MP3"""

        def progress_hook(d):
            if d['status'] == 'downloading' and progress_callback: 
                total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
                downloaded = d.get('downloaded_bytes', 0)
                if total > 0:
                    percent = (downloaded / total) * 100
                    progress_callback(percent, 'downloading')
            elif d['status'] == 'finished' and progress_callback: 
                progress_callback(95, 'converting')

        ydl_opts = {
            'format': 'bestaudio[ext=m4a]/bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality':  '128',
            }],
            'outtmpl': os. path.join(self.output_dir, '%(title)s.%(ext)s'),
            'quiet': True,
            'no_warnings':  True,
            'socket_timeout': 60,
            'retries': 5,
            'fragment_retries': 5,
            'noplaylist': True,
            'progress_hooks': [progress_hook],
            'concurrent_fragment_downloads': 4,
            'buffersize': 1024 * 16,
        }

        try:
            print("   Downloading from YouTube...")

            with yt_dlp.YoutubeDL(ydl_opts) as ydl: 
                info = ydl.extract_info(url, download=True)
                title = info.get('title', 'Unknown')

                mp3_file = None
                for f in os.listdir(self.output_dir):
                    if f.endswith('.mp3'):
                        mp3_file = f
                        break

                if mp3_file:
                    file_path = os. path.join(self.output_dir, mp3_file)
                    file_size = os.path. getsize(file_path)
                    print(f"   Done:  {mp3_file} ({file_size // 1024} KB)")

                    if progress_callback:
                        progress_callback(100, 'complete')

                    return {
                        'success': True,
                        'title': title,
                        'filename': mp3_file,
                        'path': file_path,
                        'size': file_size
                    }
                else:
                    return {
                        'success': False,
                        'error': 'Khong tao duoc file MP3. Kiem tra FFmpeg.'
                    }

        except Exception as e:
            error_msg = str(e)
            print(f"   Error: {error_msg}")

            if 'ffmpeg' in error_msg.lower() or 'ffprobe' in error_msg.lower():
                error_msg = 'FFmpeg chua duoc cai dat.'
            elif 'unavailable' in error_msg.lower():
                error_msg = 'Video khong kha dung.'
            elif 'private' in error_msg.lower():
                error_msg = 'Video rieng tu.'
            elif 'sign in' in error_msg.lower():
                error_msg = 'Video yeu cau dang nhap.'

            return {
                'success': False,
                'error':  error_msg
            }

    @staticmethod
    def validate_url(url):
        """Check if URL is a valid YouTube URL"""
        try:
            parsed = urlparse(url.strip())
            host = parsed.netloc.lower().replace('www.', '')

            if host == 'youtube.com':
                qs = parse_qs(parsed.query)
                if 'v' in qs: 
                    return True
                if parsed. path.startswith('/shorts/'):
                    return True
                return False

            if host == 'youtu.be':
                return len(parsed.path. strip('/')) > 0

            return False
        except Exception: 
            return False