import os
import subprocess
import tempfile
import re
from bs4 import BeautifulSoup
import PyPDF2

try:
    from ebooklib import epub
    HAS_EBOOKLIB = True
except ImportError:
    HAS_EBOOKLIB = False


def find_calibre():
    """Find Calibre ebook-convert executable"""
    try:
        result = subprocess.run(
            ['ebook-convert', '--version'],
            capture_output=True,
            text=True,
            timeout=10,
            shell=True
        )
        if result.returncode == 0:
            return 'ebook-convert'
    except: 
        pass

    possible_paths = [
        r'D:\Calibre\ebook-convert.exe',
        r'D:\Calibre2\ebook-convert.exe',
        r'C:\Program Files\Calibre2\ebook-convert.exe',
        r'C:\Program Files (x86)\Calibre2\ebook-convert.exe',
    ]

    for path in possible_paths:
        if os.path.exists(path):
            return path

    calibre_dir = r'D:\Calibre'
    if os.path.exists(calibre_dir):
        for root, dirs, files in os.walk(calibre_dir):
            if 'ebook-convert.exe' in files: 
                return os.path.join(root, 'ebook-convert.exe')

    return None


class EbookParser: 
    def __init__(self, file_path):
        self.file_path = file_path
        self.extension = os.path.splitext(file_path)[1].lower()

    def parse(self):
        """Parse ebook and return list of chapters"""
        try:
            if self.extension == '.epub':
                chapters = self._parse_epub()
            elif self.extension == '.pdf': 
                chapters = self._parse_pdf()
            elif self.extension == '.txt':
                chapters = self._parse_txt()
            elif self.extension == '.azw3':
                chapters = self._parse_azw3()
            else:
                raise ValueError(f"Dinh dang khong ho tro: {self.extension}")
            
            # Filter out table of contents
            return self._filter_toc(chapters)
        except Exception as e:
            print(f"Parse error: {e}")
            raise

    def _is_table_of_contents(self, chapter):
        """Check if chapter is likely a table of contents"""
        title = chapter['title'].lower()
        content = chapter['content'].lower()
        
        # Check title for TOC keywords
        toc_keywords = [
            'mục lục', 'muc luc', 'table of contents', 'contents',
            'danh mục', 'danh muc', 'index', 'phần mở đầu'
        ]
        
        for keyword in toc_keywords:
            if keyword in title:
                return True
        
        # Check content patterns
        # TOC usually has many chapter references and page numbers
        content_lines = content.split('\n')
        
        # Count lines that look like TOC entries
        toc_pattern_count = 0
        for line in content_lines[:30]:  # Check first 30 lines
            line = line.strip()
            if not line:
                continue
            
            # Patterns: "Chapter 1 ... 10", "Chương 1.....15", etc.
            if re.search(r'(chương|chuong|chapter|phần|phan)\s*\d+', line, re.IGNORECASE):
                if re.search(r'\d+\s*$', line):  # Ends with page number
                    toc_pattern_count += 1
            
            # Pattern: "Part 1 .... 25"
            if re.search(r'\.{3,}|\s{5,}', line) and re.search(r'\d+\s*$', line):
                toc_pattern_count += 1
        
        # If more than 40% of lines match TOC pattern, it's likely TOC
        if len(content_lines) > 0 and toc_pattern_count / min(len(content_lines), 30) > 0.4:
            return True
        
        # Check if content is too short and mostly numbers/dots
        if len(content) < 500:
            non_word_chars = len(re.findall(r'[.\d\s]', content))
            if non_word_chars / len(content) > 0.6:
                return True
        
        return False

    def _filter_toc(self, chapters):
        """Filter out table of contents chapters"""
        filtered = []
        
        for i, chapter in enumerate(chapters):
            # Skip first chapter if it's TOC
            if i == 0 and self._is_table_of_contents(chapter):
                print(f"   Skipping TOC: {chapter['title']}")
                continue
            
            # Skip any chapter identified as TOC
            if self._is_table_of_contents(chapter):
                print(f"   Skipping TOC: {chapter['title']}")
                continue
            
            filtered.append(chapter)
        
        return filtered

    def _parse_epub(self):
        """Parse EPUB file"""
        if not HAS_EBOOKLIB: 
            raise Exception("Thieu thu vien ebooklib")

        try:
            book = epub.read_epub(self.file_path)
        except Exception as e: 
            raise Exception(f"Khong the doc file EPUB: {e}")

        chapters = []
        chapter_num = 1

        for item in book.get_items():
            if item.get_type() == 9: 
                try:
                    soup = BeautifulSoup(item.get_content(), 'html.parser')
                    text = soup.get_text(separator='\n', strip=True)

                    if len(text.strip()) > 100:
                        title_tag = soup.find(['h1', 'h2', 'h3', 'title'])
                        title = title_tag.get_text(strip=True) if title_tag else f"Chuong {chapter_num}"

                        chapters.append({
                            'title': self._clean_title(title),
                            'content': self._clean_text(text)
                        })
                        chapter_num += 1
                except Exception as e: 
                    continue

        if not chapters:
            raise Exception("Khong tim thay noi dung trong file EPUB")

        return chapters

    def _parse_pdf(self):
        """Parse PDF file"""
        chapters = []

        try:
            with open(self.file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                total_pages = len(reader.pages)

                if total_pages == 0:
                    raise Exception("PDF khong co trang nao")

                pages_per_chapter = 15
                current_chapter = []
                chapter_num = 1

                for i, page in enumerate(reader.pages):
                    try:
                        text = page.extract_text() or ""
                        current_chapter.append(text)
                    except: 
                        continue

                    if (i + 1) % pages_per_chapter == 0 or i == total_pages - 1:
                        content = '\n'.join(current_chapter)
                        if content.strip():
                            chapters.append({
                                'title': f"Phan {chapter_num}",
                                'content': self._clean_text(content)
                            })
                            chapter_num += 1
                        current_chapter = []

        except PyPDF2.errors.PdfReadError as e:
            raise Exception(f"File PDF bi hong hoac duoc bao ve: {e}")
        except Exception as e:
            raise Exception(f"Khong the doc PDF: {e}")

        if not chapters:
            raise Exception("Khong the trich xuat text tu PDF")

        return chapters

    def _parse_txt(self):
        """Parse TXT file"""
        encodings = ['utf-8', 'utf-16', 'latin-1', 'cp1252', 'cp1258']
        content = None

        for encoding in encodings:
            try:
                with open(self.file_path, 'r', encoding=encoding) as file:
                    content = file.read()
                break
            except UnicodeDecodeError:
                continue

        if not content:
            raise Exception("Khong the doc file TXT")

        if len(content.strip()) < 50:
            raise Exception("File TXT qua ngan hoac rong")

        chapter_pattern = r'(Chuong\s+\d+|Chapter\s+\d+|PHAN\s+\d+|PART\s+\d+)'
        parts = re.split(chapter_pattern, content, flags=re.IGNORECASE)

        if len(parts) > 1:
            chapters = []
            for i in range(1, len(parts), 2):
                title = parts[i].strip()
                text = parts[i + 1] if i + 1 < len(parts) else ""
                if text.strip():
                    chapters.append({
                        'title': title,
                        'content': self._clean_text(text)
                    })
            return chapters
        else:
            return self._split_by_size(content)

    def _parse_azw3(self):
        """Parse AZW3 using Calibre"""
        print("   Processing AZW3 file...")

        calibre_path = find_calibre()

        if not calibre_path:
            raise Exception(
                "Khong tim thay Calibre!\n"
                "Vui long kiem tra:\n"
                "1. Calibre da duoc cai dat\n"
                "2. File ebook-convert.exe ton tai trong thu muc Calibre"
            )

        temp_txt = tempfile.NamedTemporaryFile(suffix='.txt', delete=False)
        temp_txt.close()

        try:
            print(f"   Converting AZW3 with Calibre...")

            if calibre_path == 'ebook-convert':
                cmd = ['ebook-convert', self.file_path, temp_txt.name]
                shell = True
            else: 
                cmd = [calibre_path, self.file_path, temp_txt.name]
                shell = False

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
                shell=shell
            )

            if result.returncode != 0:
                stderr = result.stderr[:500] if result.stderr else ""
                stdout = result.stdout[:500] if result.stdout else ""
                raise Exception(f"Calibre loi: {stderr or stdout or 'Unknown error'}")

            if not os.path.exists(temp_txt.name):
                raise Exception("Calibre khong tao duoc file output")

            file_size = os.path.getsize(temp_txt.name)
            print(f"   Converted successfully ({file_size} bytes)")

            if file_size == 0:
                raise Exception("File output rong")

            self.file_path = temp_txt.name
            self.extension = '.txt'
            chapters = self._parse_txt()

            return chapters

        except subprocess.TimeoutExpired:
            raise Exception("Calibre timeout (qua 5 phut)")
        except Exception as e:
            raise Exception(f"Loi chuyen doi AZW3: {str(e)}")
        finally:
            try:
                if os.path.exists(temp_txt.name):
                    os.unlink(temp_txt.name)
            except: 
                pass

    def _split_by_size(self, content, max_chars=6000):
        """Split content by size"""
        chapters = []
        words = content.split()
        current_chunk = []
        current_size = 0
        chapter_num = 1

        for word in words:
            current_chunk.append(word)
            current_size += len(word) + 1

            if current_size >= max_chars: 
                chapters.append({
                    'title': f"Phan {chapter_num}",
                    'content': self._clean_text(' '.join(current_chunk))
                })
                current_chunk = []
                current_size = 0
                chapter_num += 1

        if current_chunk: 
            chapters.append({
                'title': f"Phan {chapter_num}",
                'content': self._clean_text(' '.join(current_chunk))
            })

        return chapters

    def _clean_text(self, text):
        """Clean text for TTS"""
        text = re.sub(r'\n+', '\n', text)
        text = re.sub(r' +', ' ', text)
        text = re.sub(r'[•●○◦▪▫►▼▲◄★☆✓✗]', '', text)
        return text.strip()

    def _clean_title(self, title):
        """Clean chapter title"""
        title = re.sub(r'\s+', ' ', title)
        return title[:80].strip()