"""
Non-blocking keyboard input handler for workout controls.
Uses terminal input with select for cross-platform compatibility.
"""

import sys
import threading
import termios
import tty
import select


class KeyboardInputHandler:
    """
    Handles keyboard input in a non-blocking way using a background thread.
    Spacebar toggles pause/resume state.
    Works in terminal environments without requiring X11/display server.
    """
    
    def __init__(self):
        self.is_paused = False
        self.listener_thread = None
        self.lock = threading.Lock()
        self._running = False
        self._old_settings = None
        
    def start(self):
        """Start the keyboard listener in a background thread."""
        self._running = True
        self.listener_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.listener_thread.start()
        
    def stop(self):
        """Stop the keyboard listener."""
        self._running = False
        if self.listener_thread:
            self.listener_thread.join(timeout=1.0)
            
    def _listen_loop(self):
        """Background thread that listens for keyboard input."""
        try:
            # Save terminal settings
            self._old_settings = termios.tcgetattr(sys.stdin)
            tty.setcbreak(sys.stdin.fileno())
            
            while self._running:
                # Check if input is available (non-blocking)
                if select.select([sys.stdin], [], [], 0.1)[0]:
                    char = sys.stdin.read(1)
                    
                    # Check if spacebar was pressed
                    if char == ' ':
                        with self.lock:
                            self.is_paused = not self.is_paused
        except Exception:
            # Silently handle exceptions (terminal might not support this)
            pass
        finally:
            # Restore terminal settings
            if self._old_settings:
                try:
                    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self._old_settings)
                except Exception:
                    pass
            
    def get_pause_state(self):
        """Thread-safe method to get current pause state."""
        with self.lock:
            return self.is_paused
            
    def reset_pause(self):
        """Reset pause state to False."""
        with self.lock:
            self.is_paused = False
