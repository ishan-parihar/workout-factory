#!/usr/bin/env python3
"""
Test script to verify kokoro TTS integration in the workout domain.
"""

import sys
import os
sys.path.append('/home/ishanp/Documents/GitHub/Workout-Factory')

try:
    from domains.bio_physio.workout.ui.voice import VoiceEngine
    
    def test_voice_engine():
        print("Testing Voice Engine with Kokoro TTS...")
        
        # Initialize the voice engine
        voice_engine = VoiceEngine()
        
        print(f"Using Kokoro TTS: {voice_engine.use_kokoro}")
        print(f"Voice selected: {voice_engine.voice}")
        
        # Test speech generation
        test_text = "Hello! This is a test of the new Kokoro TTS system in the workout factory."
        
        print(f"Speaking: {test_text}")
        voice_engine.speak(test_text)
        
        # Wait for completion
        voice_engine.wait_for_queue(timeout=10)
        
        print("Test completed successfully!")
        
        # Cleanup
        voice_engine.shutdown()
        
    if __name__ == "__main__":
        test_voice_engine()
        
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure all dependencies are installed.")
except Exception as e:
    print(f"Test failed: {e}")
    import traceback
    traceback.print_exc()