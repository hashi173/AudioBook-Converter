# AudioBook Converter

Ứng dụng web chuyển đổi Ebook (EPUB, PDF, TXT, AZW3) và video YouTube thành file MP3 bằng giọng đọc tiếng Việt.

![Giao diện Ebook](images/1.png)

![Giao diện YouTube](images/2.png)

## Tính năng

- Chuyển đổi Ebook sang Audio (MP3)
- Tải nhạc/audio từ YouTube về MP3
- Hỗ trợ nhiều định dạng: EPUB, PDF, TXT, AZW3
- Giọng đọc tiếng Việt tự nhiên (Microsoft Edge TTS hoặc Google TTS)
- Tùy chỉnh tốc độ đọc (0.5x - 2.0x)
- Tự động phát hiện và bỏ qua mục lục
- Tải xuống từng file hoặc tất cả file ZIP
- Chọn thư mục lưu kết quả tùy chỉnh
- Giao diện hiện đại, dễ sử dụng

## Yêu cầu hệ thống

### 1. Python
- Python 3.8 trở lên
- Download tại: https://www.python.org/downloads/

Khi cài Python, nhớ tích chọn "Add Python to PATH"

### 2. FFmpeg (bắt buộc cho YouTube)
FFmpeg cần thiết để chuyển đổi video YouTube sang MP3.

**Cách cài đặt FFmpeg trên Windows:**

1. Tải FFmpeg:
   - Vào https://www.gyan.dev/ffmpeg/builds/
   - Tải file "ffmpeg-release-essentials.zip"

2. Giải nén:
   - Giải nén vào thư mục, ví dụ: C:\ffmpeg

3. Thêm vào PATH:
   - Mở "System Properties" > "Environment Variables"
   - Trong "System variables", chọn "Path" và click "Edit"
   - Click "New" và thêm đường dẫn: C:\ffmpeg\bin
   - Click "OK" để lưu

4. Kiểm tra:
   - Mở Command Prompt (CMD)
   - Gõ: ffmpeg -version
   - Nếu hiện thông tin phiên bản là thành công

### 3. Calibre (chỉ cần cho AZW3)
Nếu bạn cần chuyển đổi file AZW3 (Kindle), cần cài Calibre.

**Cách cài đặt:**

1. Tải Calibre:
   - Vào https://calibre-ebook.com/download
   - Tải bản cài đặt cho Windows

2. Cài đặt:
   - Chạy file cài đặt
   - Chọn thư mục cài đặt (khuyến nghị: D:\Calibre hoặc C:\Program Files\Calibre2)
   - Hoàn tất cài đặt

3. Kiểm tra:
   - Mở Command Prompt
   - Gõ: ebook-convert --version
   - Nếu hiện thông tin phiên bản là thành công

Lưu ý: Nếu không dùng AZW3, có thể bỏ qua bước này.

## Cài đặt

### Bước 1: Tải project

Tải và giải nén project vào thư mục trên máy tính.

### Bước 2: Cài đặt thư viện Python

Mở Command Prompt (CMD) hoặc Terminal, di chuyển đến thư mục project:

```bash
cd duong-dan-den-thu-muc-project
```

Cài đặt các thư viện cần thiết:

```bash
pip install -r requirements.txt
```

Nếu gặp lỗi, thử:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Bước 3: Cấu trúc thư mục

Đảm bảo project có cấu trúc như sau:

```
audiobook-converter/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
└── utils/
    ├── ebook_parser.py
    ├── tts_engine.py
    └── youtube_dl.py
```

## Chạy ứng dụng

### Khởi động server

Trong thư mục project, chạy lệnh:

```bash
python app.py
```

Hoặc:

```bash
python3 app.py
```

Bạn sẽ thấy thông báo:

```
==================================================
AudioBook Converter
==================================================
URL: http://localhost:5000
Stop: Ctrl+C
==================================================
```

### Truy cập ứng dụng

Mở trình duyệt web (Chrome, Edge, Firefox) và truy cập:

```
http://localhost:5000
```

Hoặc:

```
http://127.0.0.1:5000
```

## Hướng dẫn sử dụng

### Chuyển đổi Ebook sang Audio

1. Click tab "Ebook → Audio"

2. Chọn file Ebook:
   - Click vào vùng "Kéo thả file vào đây" hoặc kéo thả file trực tiếp
   - Hỗ trợ: EPUB, PDF, TXT, AZW3
   - Giới hạn: 100MB

3. Chọn thư mục lưu kết quả (tùy chọn):
   - Để trống: file sẽ lưu trong thư mục outputs của project
   - Nhập đường dẫn: ví dụ D:\Music\Audiobooks
   - Hoặc click các nút preset: Desktop, Documents, Music, Downloads

4. Cài đặt giọng đọc:
   - Giọng đọc: Chọn giọng Nam hoặc Nữ (Miền Nam)
   - Tốc độ đọc: Kéo thanh trượt từ 0.5x (chậm) đến 2.0x (nhanh)

5. Click "Bắt đầu chuyển đổi"

6. Đợi quá trình xử lý:
   - Ứng dụng sẽ tự động:
     - Phân tích cấu trúc sách
     - Tách thành các chương
     - Bỏ qua mục lục
     - Chuyển đổi từng chương sang MP3

7. Sau khi hoàn thành:
   - Danh sách file MP3 sẽ hiển thị
   - Click nút Play để nghe thử
   - Click nút Download để tải từng file
   - Click "Tải tất cả (ZIP)" để tải tất cả file một lần

### Tải nhạc từ YouTube

1. Click tab "YouTube → MP3"

2. Dán link YouTube:
   - Hỗ trợ: Video thường, YouTube Shorts
   - Ví dụ: https://www.youtube.com/watch?v=xxxxx

3. Chọn thư mục lưu (tùy chọn):
   - Để trống: file sẽ lưu trong thư mục outputs
   - Nhập đường dẫn: ví dụ D:\Music

4. Click "Tải MP3"

5. Đợi quá trình tải xuống và chuyển đổi

6. File MP3 sẽ hiển thị khi hoàn thành

Lưu ý: Chỉ sử dụng cho mục đích cá nhân, tôn trọng bản quyền nội dung.

## Xử lý lỗi thường gặp

### Lỗi: "Thieu thu vien ebooklib"

Chạy lại:
```bash
pip install ebooklib
```

### Lỗi: "FFmpeg chua duoc cai dat"

Kiểm tra FFmpeg:
```bash
ffmpeg -version
```

Nếu chưa cài hoặc chưa thêm vào PATH, xem lại phần "Yêu cầu hệ thống".

### Lỗi: "Khong tim thay Calibre"

Chỉ cần Calibre khi chuyển đổi file AZW3. Nếu dùng EPUB/PDF/TXT thì không cần.

Nếu cần Calibre:
- Kiểm tra đã cài chưa
- Kiểm tra đường dẫn trong file utils/ebook_parser.py
- Thử chạy: ebook-convert --version

### Lỗi: "Đường dẫn không hợp lệ"

Khi nhập thư mục lưu kết quả:
- Đảm bảo thư mục tồn tại hoặc có thể tạo được
- Đảm bảo có quyền ghi vào thư mục đó
- Đường dẫn Windows: D:\Music\Audiobooks
- Để trống nếu muốn dùng thư mục mặc định

### Lỗi: Edge TTS không hoạt động

Ứng dụng sẽ tự động chuyển sang dùng Google TTS nếu Edge TTS lỗi.

### Lỗi khi chuyển đổi PDF

Một số PDF được bảo vệ hoặc ở dạng ảnh (scanned) sẽ không trích xuất được text.

## Thông tin kỹ thuật

### Thư viện sử dụng

- Flask: Web framework
- edge-tts: Chuyển văn bản sang giọng nói (Microsoft)
- gTTS: Chuyển văn bản sang giọng nói (Google) - dự phòng
- ebooklib: Xử lý file EPUB
- PyPDF2: Xử lý file PDF
- BeautifulSoup4: Parse HTML/XML
- yt-dlp: Tải video/audio YouTube
- Calibre: Chuyển đổi AZW3 (tùy chọn)

### Giới hạn

- Kích thước file Ebook: Tối đa 100MB
- Độ dài chapter: Mỗi chapter tối đa 4000 ký tự (để tối ưu TTS)
- Giọng đọc: Chỉ hỗ trợ tiếng Việt
- YouTube: Chỉ tải audio, không tải video gốc

### Session & Cleanup

- Mỗi lần chuyển đổi tạo 1 session riêng
- File tạm tự động xóa sau khi xử lý
- Session cũ hơn 24 giờ tự động xóa khi khởi động app

## Dừng ứng dụng

Để dừng server, trong cửa sổ CMD/Terminal đang chạy app.py:

- Nhấn Ctrl + C
- Hoặc đóng cửa sổ CMD/Terminal

## Gỡ lỗi nâng cao

### Kiểm tra Python và pip

```bash
python --version
pip --version
```

### Kiểm tra thư viện đã cài

```bash
pip list
```

### Cài lại thư viện từ đầu

```bash
pip uninstall -r requirements.txt -y
pip install -r requirements.txt
```

### Xem log chi tiết

Khi chạy app.py, mọi lỗi sẽ hiển thị trong cửa sổ CMD/Terminal.

## Liên hệ và hỗ trợ

Nếu gặp vấn đề:

1. Kiểm tra lại các bước cài đặt
2. Đảm bảo đã cài đủ Python, FFmpeg, Calibre (nếu cần)
3. Kiểm tra log lỗi trong CMD/Terminal
4. Thử với file Ebook/video khác để kiểm tra

## Giấy phép

Dự án này được tạo ra cho mục đích học tập và sử dụng cá nhân.

Tôn trọng bản quyền:
- Chỉ chuyển đổi sách bạn sở hữu hợp pháp
- Không phân phối lại nội dung có bản quyền
- YouTube: Chỉ tải nội dung bạn có quyền sử dụng

## Ghi chú

- Lần đầu chạy có thể hơi chậm do tải model TTS
- Edge TTS cần kết nối internet
- Google TTS (dự phòng) chất lượng thấp hơn Edge TTS
- Chất lượng giọng đọc tốt nhất với file EPUB và TXT
- PDF và AZW3 có thể có lỗi format hoặc thiếu nội dung