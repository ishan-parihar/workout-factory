import shutil
import subprocess

class Hardware:
    def __init__(self):
        self.has_tts = shutil.which("termux-tts-speak") is not None
        self.has_vibrate = shutil.which("termux-vibrate") is not None

    def speak(self, text):
        if self.has_tts:
            subprocess.Popen(["termux-tts-speak", text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # Else: Do nothing, TUI handles text display

    def vibrate(self, duration_ms=500):
        if self.has_vibrate:
            subprocess.Popen(["termux-vibrate", "-d", str(duration_ms)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
