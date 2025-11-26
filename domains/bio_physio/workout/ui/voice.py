import threading
import queue
import os
import time
import asyncio
import pygame
import subprocess
import json
import hashlib
from pathlib import Path
from dataclasses import dataclass
from typing import Union, Optional

# Initialize Pygame Mixer
try:
    pygame.mixer.init()
except Exception as e:
    print(f"Audio Init Error: {e}")

@dataclass
class SpeechItem:
    text: str
    priority: bool = False

@dataclass
class PauseItem:
    duration: float

class VoiceEngine:
    def __init__(self):
        self.voice = "am_adam"  # Using approved male voice
        self.queue = queue.Queue()
        self.cache_dir = "/tmp/titan_lifeos_cache"
        self.voice_cache_dir = "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache"
        self.caption_callback = None
        self.is_running = True
        self.use_kokoro = self._check_kokoro_availability()
        
        # Load voice lookup for instant access
        self.voice_lookup = self._load_voice_lookup()
        
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)

        # Start worker thread
        self.worker_thread = threading.Thread(target=self._worker, daemon=True)
        self.worker_thread.start()

    def _check_kokoro_availability(self):
        """Check if kokoro-tts is available and working."""
        try:
            # Check if model files exist
            model_path = Path("/home/ishanp/Documents/GitHub/Workout-Factory/kokoro-v1.0.int8.onnx")
            voices_path = Path("/home/ishanp/Documents/GitHub/Workout-Factory/voices-v1.0.bin")
            
            if not (model_path.exists() and voices_path.exists()):
                print("Kokoro model files not found, falling back to edge-tts")
                return False
            
            # Check if CLI is available and working
            result = subprocess.run([
                "/home/ishanp/.local/bin/kokoro-tts", 
                "--help-voices",
                "--model", str(model_path),
                "--voices", str(voices_path)
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                print("Kokoro TTS is available and working!")
                return True
            else:
                print(f"Kokoro CLI check failed: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"Kokoro availability check failed: {e}, using edge-tts")
            return False

    def _load_voice_lookup(self):
        """Load voice lookup table for instant access to cached audio."""
        # Try comprehensive lookup first
        lookup_file = f"{self.voice_cache_dir}/comprehensive_voice_lookup.json"
        
        if os.path.exists(lookup_file):
            try:
                with open(lookup_file, 'r') as f:
                    lookup = json.load(f)
                    print(f"✅ Loaded comprehensive voice cache: {lookup.get('total_messages', 0)} messages")
                    return lookup
            except Exception as e:
                print(f"Failed to load comprehensive voice lookup: {e}")
        
        # Try warmup/cooldown lookup
        lookup_file = f"{self.voice_cache_dir}/warmup_cooldown_voice_lookup.json"
        
        if os.path.exists(lookup_file):
            try:
                with open(lookup_file, 'r') as f:
                    lookup = json.load(f)
                    print(f"✅ Loaded warmup/cooldown voice cache: {len(lookup.get('files', {}))} messages")
                    return lookup
            except Exception as e:
                print(f"Failed to load warmup/cooldown voice lookup: {e}")
        
        # Fallback to regular lookup
        lookup_file = f"{self.voice_cache_dir}/voice_lookup.json"
        
        if os.path.exists(lookup_file):
            try:
                with open(lookup_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Failed to load voice lookup: {e}")
        
        return {"files": {}, "patterns": {}}

    def _get_cached_audio_path(self, text):
        """Get path to cached audio file if available with improved pattern matching."""
        text_lower = text.lower().strip()
        
        # Exact text matching (highest priority)
        exact_matches = {
            "welcome to the iron temple. today's focus is": "static/welcome.wav",
            "phase 1: ramp warmup. mobilize and potentiate.": "static/phase1_ramp.wav",
            "warmup complete. prepare for the work.": "static/warmup_complete.wav",
            "workout complete. beginning decompression.": "static/workout_complete.wav",
            "workout paused": "static/workout_paused.wav",
            "resuming": "static/resuming.wav",
            "ten seconds": "static/ten_seconds.wav",
            "rest": "static/rest.wav",
            "go": "static/go.wav",
            "round complete": "static/round_complete.wav",
            "session terminated. well done.": "static/session_terminated.wav"
        }
        
        # Check for exact matches first (avoid false positives)
        for exact_text, cached_path in exact_matches.items():
            if text_lower == exact_text:
                full_path = f"{self.voice_cache_dir}/{cached_path}"
                if os.path.exists(full_path):
                    return full_path
        
        # Enhanced context-aware matching (avoid conflicts)
        context_patterns = [
            # Pause/Resume messages (high priority for exact matches)
            (["workout paused"], "static/workout_paused.wav"),
            (["resuming"], "static/resuming.wav"),
            
            # Time-based messages
            (["ten seconds"], "static/ten_seconds.wav"),
            (["rest"], "static/rest.wav"),
            (["go", "start"], "static/go.wav"),
            
            # Phase transitions (specific patterns)
            (["warmup complete"], "static/warmup_complete.wav"),
            (["workout complete"], "static/workout_complete.wav"),
            (["round complete"], "static/round_complete.wav"),
            (["session terminated"], "static/session_terminated.wav"),
            
            # Welcome and phases
            (["welcome", "iron temple", "focus"], "static/welcome.wav"),
            (["phase 1", "ramp", "warmup"], "static/phase1_ramp.wav"),
            
            # CNS and neural messages
            (["engaging central nervous system"], "static/engaging_cns.wav"),
            (["neural drive active"], "static/neural_drive_active.wav"),
            (["focus", "extend", "warmup"], "static/focus_extend_warmup.wav")
        ]
        
        for keywords, cached_path in context_patterns:
            # Only match if ALL keywords are present (prevents false positives)
            if all(keyword in text_lower for keyword in keywords):
                full_path = f"{self.voice_cache_dir}/{cached_path}"
                if os.path.exists(full_path):
                    return full_path
        
        # Check for warmup/cooldown exercise cache (priority for these critical phases)
        warmup_cooldown_cache = self._get_warmup_cooldown_exercise_cache(text)
        if warmup_cooldown_cache:
            return warmup_cooldown_cache
        
        # Check for comprehensive exercise cache (enhanced cache first)
        comprehensive_cache = self._get_comprehensive_exercise_cache(text)
        if comprehensive_cache:
            return comprehensive_cache
        
        # Exercise announcements (legacy support)
        exercise_keywords = ["push-ups", "squats", "planks", "mountain climbers", "burpees", 
                           "pull-ups", "lunges", "jumping jacks", "crunches", "high knees"]
        
        for exercise in exercise_keywords:
            if exercise in text_lower:
                # Try to find exercise variant
                if "get ready" in text_lower or "ready" in text_lower:
                    cached_file = f"{self.voice_cache_dir}/exercises/ready_{exercise.replace(' ', '_')}.wav"
                elif "perform" in text_lower:
                    cached_file = f"{self.voice_cache_dir}/exercises/perform_{exercise.replace(' ', '_')}.wav"
                else:
                    cached_file = f"{self.voice_cache_dir}/exercises/transition_{exercise.replace(' ', '_')}.wav"
                
                if os.path.exists(cached_file):
                    return cached_file
        
        return None
    
    def _get_warmup_cooldown_exercise_cache(self, text):
        """Look specifically for warmup and cooldown exercises in cache."""
        text_lower = text.lower().strip()
        
        # Check warmup_cooldown directory first
        warmup_dir = f"{self.voice_cache_dir}/warmup_cooldown"
        if os.path.exists(warmup_dir):
            # Get all warmup/cooldown cache files
            for filename in os.listdir(warmup_dir):
                if filename.endswith('.wav'):
                    # Extract the exercise name pattern from filename
                    file_base = filename.replace('.wav', '')
                    
                    # Parse filename to get exercise name and message type
                    parts = file_base.split('_')
                    if len(parts) >= 3:
                        category = parts[0]  # warmup or cooldown
                        msg_type = parts[1]  # perform, explain, transition, coach
                        exercise_parts = parts[2:]  # rest is exercise name
                        exercise_name = ' '.join(exercise_parts).replace('_', ' ')
                        
                        # Build expected message based on category and type
                        if category == 'warmup':
                            if msg_type == 'perform':
                                expected_msg = f"perform {exercise_name}."
                            elif msg_type == 'explain':
                                # This is more complex as we need the "why" part
                                # For now, just check if the exercise name appears
                                pass
                            elif msg_type == 'transition':
                                expected_msg = f"transition to warmup: {exercise_name}."
                            elif msg_type == 'coach':
                                expected_msg = f"{exercise_name}. focus on form over speed. quality beats quantity."
                        elif category == 'cooldown':
                            if msg_type == 'transition':
                                expected_msg = f"transition to {exercise_name}."
                            elif msg_type == 'explain':
                                # This is more complex as we need the "why" part
                                # For now, just check if the exercise name appears
                                pass
                            elif msg_type == 'coach':
                                expected_msg = f"{exercise_name}. recovery is when the magic happens. embrace it."
                        
                        # Check if this message matches
                        if 'expected_msg' in locals() and text_lower == expected_msg.lower():
                            cached_file = f"{warmup_dir}/{filename}"
                            if os.path.exists(cached_file):
                                return cached_file
        
        # Also check the voice lookup for warmup/cooldown messages
        for filename, file_info in self.voice_lookup.get("files", {}).items():
            if filename.startswith(('warmup_', 'cooldown_')):
                message = file_info.get("message", "").lower()
                if text_lower == message:
                    cached_file = f"{self.voice_cache_dir}/{file_info['path']}"
                    if os.path.exists(cached_file):
                        return cached_file
        
        return None
    
    def _get_comprehensive_exercise_cache(self, text):
        """Look for exercises in the comprehensive cache."""
        text_lower = text.lower().strip()
        
        # Check comprehensive cache patterns
        for filename, file_info in self.voice_lookup.get("files", {}).items():
            message = file_info.get("message", "").lower()
            
            # Check if this text matches a cached exercise message
            if self._text_matches_exercise(text_lower, message, filename):
                cached_file = f"{self.voice_cache_dir}/{file_info['path']}"
                if os.path.exists(cached_file):
                    return cached_file
        
        return None
    
    def _text_matches_exercise(self, input_text, cached_message, filename):
        """Check if input text matches a cached exercise message."""
        # Direct match
        if input_text == cached_message:
            return True
        
        # Strict matching for exercise names to avoid false positives
        if any(pattern in filename for pattern in ['perform_', 'ready_', 'transition_', 'explain_', 'coach_']):
            # Extract exercise name from filename
            parts = filename.split('_')
            if len(parts) > 1:
                exercise_name_part = ' '.join(parts[1:]).replace('_', ' ')
                
                # STRICT: Exercise name must be explicitly present in the input text
                if exercise_name_part not in input_text:
                    return False
                
                # STRICT: If the input text is short, it must be a very close match
                if len(input_text) < len(exercise_name_part) + 10:
                     if exercise_name_part not in input_text:
                         return False
                
                return True
        
        return False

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
        self.queue.put(SpeechItem(text=text, priority=priority))
        
    def pause(self, duration: float):
        """
        Adds a pause to the speech queue.
        """
        self.queue.put(PauseItem(duration=duration))
    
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
        """
        while self.is_running:
            try:
                item = self.queue.get(timeout=1)
                if item is None:
                    continue

                if isinstance(item, PauseItem):
                    time.sleep(item.duration)
                    self.queue.task_done()
                    continue
                
                if not isinstance(item, SpeechItem):
                    # Fallback for legacy string items if any slip through
                    if isinstance(item, str):
                        item = SpeechItem(text=item)
                    else:
                        self.queue.task_done()
                        continue

                text = item.text

                # Update Caption
                if self.caption_callback:
                    self.caption_callback(text)

                # Try to use cached audio first
                cached_path = self._get_cached_audio_path(text)
                
                # Generate Audio (or check cache)
                filename = self._get_filename(text)
                filepath = os.path.join(self.cache_dir, filename)

                if cached_path and os.path.exists(cached_path):
                    # Use cached audio for instant playback
                    # print(f"🎵 Using cached audio for: {text[:50]}...")
                    
                    # Copy cached file to runtime cache for compatibility
                    try:
                        import shutil
                        shutil.copy2(cached_path, filepath)
                    except Exception as e:
                        print(f"Cache copy failed: {e}")
                        # If copy fails, use original cached path
                        filepath = cached_path
                
                elif not os.path.exists(filepath):
                    try:
                        if self.use_kokoro:
                            self._generate_audio_kokoro(text, filepath)
                        else:
                            # Fallback to edge-tts
                            self._generate_audio_edge(text, filepath)
                    except Exception as e:
                        print(f"TTS Generation Error: {e}")
                        self.queue.task_done()
                        continue

                # Play Audio (Sync)
                self._play_audio(filepath)
                
                self.queue.task_done()

            except queue.Empty:
                continue
            except Exception as e:
                print(f"Voice Worker Error: {e}")

    def _generate_audio_kokoro(self, text, filepath):
        """Generate audio using kokoro-tts CLI."""
        try:
            model_path = "/home/ishanp/Documents/GitHub/Workout-Factory/kokoro-v1.0.int8.onnx"
            voices_path = "/home/ishanp/Documents/GitHub/Workout-Factory/voices-v1.0.bin"
            
            # Use stdin for direct text input
            result = subprocess.run([
                "/home/ishanp/.local/bin/kokoro-tts",
                "-",  # Use stdin
                filepath,
                "--model", model_path,
                "--voices", voices_path,
                "--voice", self.voice
            ], input=text, text=True, capture_output=True, timeout=60)
            
            if result.returncode != 0:
                raise Exception(f"Kokoro CLI failed: {result.stderr}")
                
            # print(f"🎤 Generated audio with Kokoro TTS: {filepath}")
                
        except Exception as e:
            print(f"Kokoro TTS Error: {e}")
            raise

    def _generate_audio_edge(self, text, filepath):
        """Generate audio using edge-tts (fallback)."""
        try:
            import edge_tts
            
            async def _generate():
                communicate = edge_tts.Communicate(text, "en-US-ChristopherNeural")
                await communicate.save(filepath)
            
            asyncio.run(_generate())
            print(f"🎤 Generated audio with Edge TTS (fallback): {filepath}")
            
        except Exception as e:
            print(f"Edge TTS Error: {e}")
            raise

    def _get_filename(self, text):
        # Simple hash-like filename
        return f"{hash(text)}.wav"  # Kokoro generates WAV files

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

    def get_available_voices(self):
        """Get list of available voices from kokoro-tts."""
        if not self.use_kokoro:
            return ["en-US-ChristopherNeural"]  # Fallback voice
        
        try:
            model_path = "/home/ishanp/Documents/GitHub/Workout-Factory/kokoro-v1.0.int8.onnx"
            voices_path = "/home/ishanp/Documents/GitHub/Workout-Factory/voices-v1.0.bin"
            
            result = subprocess.run([
                "/home/ishanp/.local/bin/kokoro-tts",
                "--help-voices",
                "--model", model_path,
                "--voices", voices_path
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                # Parse voice list from output
                voices = []
                for line in result.stdout.split('\n'):
                    if line.strip() and any(char.isdigit() for char in line[:3]):
                        # Extract voice name (e.g., "1. af_alloy")
                        parts = line.split('.')
                        if len(parts) > 1:
                            voice_name = parts[1].strip()
                            voices.append(voice_name)
                return voices
            
        except Exception as e:
            print(f"Failed to get voice list: {e}")
        
        # Fallback to default voices
        return ["af_sarah", "am_adam", "bf_emma", "af_nova"]

    def set_voice(self, voice_name):
        """Set the voice to use for TTS."""
        available_voices = self.get_available_voices()
        if voice_name in available_voices:
            self.voice = voice_name
            print(f"Voice set to: {voice_name}")
        else:
            print(f"Voice '{voice_name}' not available. Available voices: {available_voices}")

    def cache_text(self, text):
        """Pre-cache audio for specific text to ensure instant playback."""
        cached_path = self._get_cached_audio_path(text)
        if cached_path:
            return True  # Already cached
        
        # Generate and cache the audio
        try:
            cache_filename = f"{hashlib.md5(text.encode()).hexdigest()}.wav"
            cache_path = f"{self.voice_cache_dir}/generated/{cache_filename}"
            
            os.makedirs(f"{self.voice_cache_dir}/generated", exist_ok=True)
            
            if self.use_kokoro:
                model_path = "/home/ishanp/Documents/GitHub/Workout-Factory/kokoro-v1.0.int8.onnx"
                voices_path = "/home/ishanp/Documents/GitHub/Workout-Factory/voices-v1.0.bin"
                
                result = subprocess.run([
                    "/home/ishanp/.local/bin/kokoro-tts",
                    "-",  # stdin
                    cache_path,
                    "--model", model_path,
                    "--voices", voices_path,
                    "--voice", self.voice
                ], input=text, text=True, capture_output=True, timeout=60)
                
                if result.returncode == 0:
                    print(f"✅ Pre-cached: {text[:50]}...")
                    return True
                    
        except Exception as e:
            print(f"❌ Pre-caching failed: {e}")
        
        return False

    def get_cache_stats(self):
        """Get statistics about the voice cache."""
        stats = {
            "cached_files": 0,
            "total_size": 0,
            "directories": []
        }
        
        if os.path.exists(self.voice_cache_dir):
            for root, dirs, files in os.walk(self.voice_cache_dir):
                wav_files = [f for f in files if f.endswith('.wav')]
                stats["cached_files"] += len(wav_files)
                
                dir_size = 0
                for file in wav_files:
                    filepath = os.path.join(root, file)
                    dir_size += os.path.getsize(filepath)
                
                stats["total_size"] += dir_size
                stats["directories"].append({
                    "path": root.replace(self.voice_cache_dir, ""),
                    "files": len(wav_files),
                    "size": dir_size
                })
        
        return stats

    def shutdown(self):
        self.is_running = False
        # Cleanup cache
        if os.path.exists(self.cache_dir):
            import shutil
            shutil.rmtree(self.cache_dir)