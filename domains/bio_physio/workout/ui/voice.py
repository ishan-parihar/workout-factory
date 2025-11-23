import threading
import queue
import os
import time
import asyncio
import edge_tts
import pygame

# Initialize Pygame Mixer (Suppress prompt in main.py, but init here if needed)
try:
    pygame.mixer.init()
except Exception as e:
    print(f"Audio Init Error: {e}")

class VoiceEngine:
    def __init__(self):
        self.voice = "en-US-ChristopherNeural"
        self.queue = queue.Queue()
        self.cache_dir = "/tmp/titan_lifeos_cache"
        self.caption_callback = None
        self.is_running = True
        
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)

        # Start worker thread
        self.worker_thread = threading.Thread(target=self._worker, daemon=True)
        self.worker_thread.start()

    def set_caption_callback(self, callback):
        """
        Callback function(text) to update UI caption.
        """
        self.caption_callback = callback

    def speak(self, text, priority=False):
        """
        Adds text to the speech queue.
        Non-blocking - returns immediately.
        """
        self.queue.put(text)
    
    def wait_for_queue(self, timeout=None):
        """
        Wait for the voice queue to empty.
        Useful when you need to ensure voice announcements finish before proceeding.
        """
        if timeout:
            import time
            start = time.time()
            while not self.queue.empty() and (time.time() - start) < timeout:
                time.sleep(0.1)
        else:
            self.queue.join()

    def _worker(self):
        """
        Background thread that processes the speech queue.
        Runs its own asyncio loop for edge-tts.
        """
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        while self.is_running:
            try:
                text = self.queue.get(timeout=1)
                if text is None:
                    continue

                # Update Caption
                if self.caption_callback:
                    self.caption_callback(text)

                # Generate Audio (or check cache)
                filename = self._get_filename(text)
                filepath = os.path.join(self.cache_dir, filename)

                if not os.path.exists(filepath):
                    # Run async generation in this thread's loop (non-blocking)
                    # Use run_until_complete but it's in a separate thread so it won't block main
                    try:
                        loop.run_until_complete(self._generate_audio(text, filepath))
                    except Exception as e:
                        print(f"TTS Generation Error: {e}")
                        continue

                # Play Audio (Sync)
                self._play_audio(filepath)
                
                self.queue.task_done()

            except queue.Empty:
                continue
            except Exception as e:
                print(f"Voice Worker Error: {e}")
        
        loop.close()

    def _get_filename(self, text):
        # Simple hash-like filename
        return f"{hash(text)}.mp3"

    async def _generate_audio(self, text, filepath):
        try:
            communicate = edge_tts.Communicate(text, self.voice)
            await communicate.save(filepath)
        except Exception as e:
            print(f"TTS Generation Error: {e}")

    def _play_audio(self, filepath):
        try:
            if os.path.exists(filepath):
                pygame.mixer.music.load(filepath)
                pygame.mixer.music.play()
                # Use a more efficient polling interval
                while pygame.mixer.music.get_busy():
                    time.sleep(0.05)  # Reduced from 0.1 to 0.05 for better responsiveness
        except Exception as e:
            print(f"Playback Error: {e}")

    def shutdown(self):
        self.is_running = False
        # Cleanup cache
        if os.path.exists(self.cache_dir):
            import shutil
            shutil.rmtree(self.cache_dir)
