import os
import asyncio
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    import edge_tts
    HAS_EDGE_TTS = True
except ImportError: 
    HAS_EDGE_TTS = False

try:
    from gtts import gTTS
    HAS_GTTS = True
except ImportError:
    HAS_GTTS = False


class TTSEngine:
    def __init__(self, voice="vi-VN-HoaiMyNeural", rate="+0%", volume="+0%"):
        self.voice = voice
        self.rate = rate
        self. volume = volume
        self.use_edge = HAS_EDGE_TTS
        self.failed_edge = False

    def _convert_edge_sync(self, text, output_path):
        """Convert using Edge TTS (sync wrapper)"""
        async def _convert():
            communicate = edge_tts. Communicate(
                text=text,
                voice=self.voice,
                rate=self.rate,
                volume=self.volume
            )
            await communicate.save(output_path)

        loop = asyncio.new_event_loop()
        asyncio. set_event_loop(loop)
        try:
            loop. run_until_complete(_convert())
        finally:
            loop.close()

    def _convert_gtts(self, text, output_path):
        """Convert using Google TTS"""
        tts = gTTS(text=text, lang='vi', slow=False)
        tts.save(output_path)

    def convert_single(self, text, output_path):
        """Convert single text to audio"""
        if self.use_edge and not self.failed_edge:
            try:
                self._convert_edge_sync(text, output_path)
                return True
            except Exception as e: 
                print(f"   Edge TTS failed: {e}")
                self.failed_edge = True
                self.use_edge = False

        if HAS_GTTS:
            try: 
                self._convert_gtts(text, output_path)
                return True
            except Exception as e:
                print(f"   gTTS failed: {e}")
                return False

        return False

    def convert_chapter(self, args):
        """Convert a single chapter (for parallel processing)"""
        index, chapter, output_dir = args

        safe_title = "". join(c for c in chapter['title'] if c. isalnum() or c in (' ', '-', '_'))
        safe_title = safe_title[: 50]. strip() or f"chapter_{index+1}"
        output_path = os.path. join(output_dir, f"{index+1:03d}_{safe_title}.mp3")

        content = chapter['content']. strip()

        if not content or len(content) < 20:
            return None

        if len(content) > 4000:
            content = content[:4000]

        try:
            success = self.convert_single(content, output_path)
            if success and os.path.exists(output_path):
                return {
                    'path': output_path,
                    'title': chapter['title'],
                    'filename': os.path. basename(output_path)
                }
        except Exception as e: 
            print(f"   Error chapter {index+1}: {e}")

        return None

    def convert_chapters(self, chapters, output_dir, progress_callback=None):
        """Convert all chapters with parallel processing"""
        output_files = []
        total = len(chapters)

        engine_name = 'Edge TTS' if (self.use_edge and not self.failed_edge) else 'Google TTS'
        print(f"Converting {total} chapters using {engine_name}...")

        max_workers = min(4, total)
        args_list = [(i, ch, output_dir) for i, ch in enumerate(chapters)]

        completed = 0
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(self. convert_chapter, args): args[0] for args in args_list}

            for future in as_completed(futures):
                idx = futures[future]
                completed += 1

                try:
                    result = future.result()
                    if result:
                        output_files.append(result)
                        print(f"   [{completed}/{total}] Done: {result['title'][: 40]}")
                    else:
                        print(f"   [{completed}/{total}] Skipped")
                except Exception as e:
                    print(f"   [{completed}/{total}] Error: {e}")

                if progress_callback: 
                    progress_callback(completed, total, chapters[idx]['title'], 'processing')

        output_files.sort(key=lambda x: x['filename'])
        print(f"Completed: {len(output_files)}/{total} files")
        return output_files

    @staticmethod
    def parse_rate(speed):
        if speed == 1.0:
            return "+0%"
        elif speed > 1.0:
            return f"+{int((speed - 1.0) * 100)}%"
        else:
            return f"-{int((1.0 - speed) * 100)}%"