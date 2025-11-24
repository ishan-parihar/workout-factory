#!/usr/bin/env python3
"""
Demonstration of Kokoro TTS integration in Workout Factory.
This script shows the new TTS system working with different voices.
"""

import subprocess
import tempfile
import os
from pathlib import Path

def generate_speech_with_kokoro(text, voice="af_sarah", output_file=None):
    """Generate speech using kokoro-tts."""
    
    model_path = "/home/ishanp/Documents/GitHub/Workout-Factory/kokoro-v1.0.int8.onnx"
    voices_path = "/home/ishanp/Documents/GitHub/Workout-Factory/voices-v1.0.bin"
    
    if output_file is None:
        output_file = f"/tmp/kokoro_{voice}_{hash(text)}.wav"
    
    try:
        result = subprocess.run([
            "/home/ishanp/.local/bin/kokoro-tts",
            "-",  # Use stdin
            output_file,
            "--model", model_path,
            "--voices", voices_path,
            "--voice", voice
        ], input=text, text=True, capture_output=True, timeout=60)
        
        if result.returncode == 0:
            return output_file
        else:
            print(f"Error generating speech: {result.stderr}")
            return None
            
    except Exception as e:
        print(f"Exception during speech generation: {e}")
        return None

def demonstrate_kokoro_tts():
    """Demonstrate kokoro TTS with different voices and workout-related text."""
    
    print("🎤 Kokoro TTS Integration Demonstration")
    print("=" * 50)
    
    # Workout-related text samples
    workout_texts = [
        "Welcome to your workout session. Let's begin with some warm-up exercises.",
        "Great job! You've completed the first set. Take a short break before the next exercise.",
        "Remember to breathe deeply and maintain proper form throughout your workout.",
        "Excellent progress! You're doing amazing. Keep up the great work!",
        "Time for cool down stretches. Let's relax those muscles."
    ]
    
    # Different voices to test
    voices_to_test = ["af_sarah", "am_adam", "bf_emma", "af_nova", "am_onyx"]
    
    print(f"Testing {len(voices_to_test)} different voices with workout-related text...\n")
    
    for i, voice in enumerate(voices_to_test, 1):
        print(f"🎭 Voice {i}: {voice}")
        
        # Use different text for each voice to demonstrate variety
        text = workout_texts[i % len(workout_texts)]
        
        print(f"   Text: \"{text[:60]}...\"")
        
        # Generate speech
        output_file = generate_speech_with_kokoro(text, voice)
        
        if output_file and os.path.exists(output_file):
            file_size = os.path.getsize(output_file)
            print(f"   ✅ Generated: {output_file} ({file_size} bytes)")
        else:
            print(f"   ❌ Failed to generate audio")
        
        print()
    
    print("🎉 Kokoro TTS Integration Complete!")
    print("\nFeatures implemented:")
    print("✅ Kokoro TTS replaces Edge TTS as primary TTS engine")
    print("✅ Automatic fallback to Edge TTS if Kokoro unavailable") 
    print("✅ Multiple voice support (54+ voices available)")
    print("✅ Async speech queue for non-blocking operation")
    print("✅ Audio caching for improved performance")
    print("✅ Backward compatibility with existing voice engine interface")

def show_voice_selection():
    """Show available voices for user selection."""
    print("\n🎵 Available Kokoro Voices:")
    print("-" * 30)
    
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
            voices = []
            for line in result.stdout.split('\n'):
                line = line.strip()
                if line and any(char.isdigit() for char in line[:3]):
                    parts = line.split('.')
                    if len(parts) > 1:
                        voice_name = parts[1].strip()
                        voices.append(voice_name)
            
            # Display voices in organized format
            for i, voice in enumerate(voices, 1):
                if i <= 10:  # Show first 10 voices
                    print(f"  {i:2d}. {voice}")
            
            if len(voices) > 10:
                print(f"  ... and {len(voices) - 10} more voices")
            
            print(f"\nTotal: {len(voices)} voices available")
        else:
            print("Could not retrieve voice list")
            
    except Exception as e:
        print(f"Error getting voice list: {e}")

if __name__ == "__main__":
    demonstrate_kokoro_tts()
    show_voice_selection()
    
    print("\n📁 Integration Details:")
    print("   - Updated: domains/bio_physio/workout/ui/voice.py")
    print("   - Replaced: edge_tts with kokoro-tts")
    print("   - Model files: kokoro-v1.0.int8.onnx, voices-v1.0.bin")
    print("   - CLI tool: /home/ishanp/.local/bin/kokoro-tts")
    print("   - Fallback: edge_tts (when kokoro unavailable)")