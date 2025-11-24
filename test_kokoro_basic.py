#!/usr/bin/env python3
"""
Basic test for kokoro TTS integration without full dependencies.
"""

import sys
import os
import subprocess
from pathlib import Path

def test_kokoro_availability():
    """Test if kokoro-tts is available."""
    print("Testing Kokoro TTS availability...")
    
    # Check model files
    model_path = Path("/home/ishanp/Documents/GitHub/Workout-Factory/kokoro-v1.0.int8.onnx")
    voices_path = Path("/home/ishanp/Documents/GitHub/Workout-Factory/voices-v1.0.bin")
    
    print(f"Model file exists: {model_path.exists()}")
    print(f"Voices file exists: {voices_path.exists()}")
    
    # Test CLI availability
    try:
        result = subprocess.run([
            "/home/ishanp/.local/bin/kokoro-tts",
            "--help-voices",
            "--model", str(model_path),
            "--voices", str(voices_path)
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("✅ Kokoro CLI is working!")
            
            # Test actual audio generation
            print("Testing audio generation...")
            test_result = subprocess.run([
                "/home/ishanp/.local/bin/kokoro-tts",
                "-",  # Use stdin
                "/tmp/test_kokoro.wav",
                "--model", str(model_path),
                "--voices", str(voices_path),
                "--voice", "af_sarah"
            ], input="Hello, this is a test of Kokoro TTS!", text=True, capture_output=True, timeout=30)
            
            if test_result.returncode == 0:
                print("✅ Audio generation successful!")
                if os.path.exists("/tmp/test_kokoro.wav"):
                    print(f"✅ Audio file created: /tmp/test_kokoro.wav")
                    print(f"File size: {os.path.getsize('/tmp/test_kokoro.wav')} bytes")
                return True
            else:
                print(f"❌ Audio generation failed: {test_result.stderr}")
                return False
        else:
            print(f"❌ Kokoro CLI failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing kokoro: {e}")
        return False

def test_voice_list():
    """Test getting available voices."""
    print("\nTesting voice list...")
    
    try:
        model_path = Path("/home/ishanp/Documents/GitHub/Workout-Factory/kokoro-v1.0.int8.onnx")
        voices_path = Path("/home/ishanp/Documents/GitHub/Workout-Factory/voices-v1.0.bin")
        
        result = subprocess.run([
            "/home/ishanp/.local/bin/kokoro-tts",
            "--help-voices",
            "--model", str(model_path),
            "--voices", str(voices_path)
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("Available voices:")
            voices = []
            for line in result.stdout.split('\n'):
                if line.strip() and any(char.isdigit() for char in line[:3]):
                    parts = line.split('.')
                    if len(parts) > 1:
                        voice_name = parts[1].strip()
                        voices.append(voice_name)
                        print(f"  - {voice_name}")
            
            print(f"\nTotal voices available: {len(voices)}")
            return True
        else:
            print(f"Failed to get voice list: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"Error getting voice list: {e}")
        return False

def test_fallback_to_edge():
    """Test that edge-tts is still available as fallback."""
    print("\nTesting Edge TTS fallback...")
    
    try:
        import edge_tts
        print("✅ Edge TTS module is available")
        return True
    except ImportError:
        print("❌ Edge TTS module not available")
        return False

if __name__ == "__main__":
    print("=== Kokoro TTS Integration Test ===\n")
    
    kokoro_ok = test_kokoro_availability()
    voices_ok = test_voice_list()
    edge_ok = test_fallback_to_edge()
    
    print(f"\n=== Test Results ===")
    print(f"Kokoro TTS: {'✅ PASS' if kokoro_ok else '❌ FAIL'}")
    print(f"Voice List: {'✅ PASS' if voices_ok else '❌ FAIL'}")
    print(f"Edge TTS Fallback: {'✅ PASS' if edge_ok else '❌ FAIL'}")
    
    if kokoro_ok and voices_ok:
        print("\n🎉 Kokoro TTS integration is working!")
    else:
        print("\n⚠️  Some tests failed. Check the output above.")
    
    # Cleanup test file
    if os.path.exists("/tmp/test_kokoro.wav"):
        os.remove("/tmp/test_kokoro.wav")