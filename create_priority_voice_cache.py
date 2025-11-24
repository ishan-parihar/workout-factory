#!/usr/bin/env python3
"""
Priority TTS Cache Generator for Workout Factory
Generates the most essential audio files for immediate latency reduction
"""

import os
import subprocess
import json
from pathlib import Path

# Configuration
WORKOUT_DIR = "/home/ishanp/Documents/GitHub/Workout-Factory"
CACHE_DIR = f"{WORKOUT_DIR}/voice_cache"
MODEL_PATH = f"{WORKOUT_DIR}/kokoro-v1.0.int8.onnx"
VOICES_PATH = f"{WORKOUT_DIR}/voices-v1.0.bin"
VOICE = "am_adam"  # Approved male voice

def ensure_cache_dir():
    """Create cache directory structure"""
    os.makedirs(CACHE_DIR, exist_ok=True)
    os.makedirs(f"{CACHE_DIR}/static", exist_ok=True)
    os.makedirs(f"{CACHE_DIR}/exercises", exist_ok=True)
    os.makedirs(f"{CACHE_DIR}/common", exist_ok=True)
    print(f"✅ Cache directory: {CACHE_DIR}")

def generate_audio_file(text, output_path, voice=VOICE):
    """Generate audio file using kokoro-tts"""
    try:
        result = subprocess.run([
            "/home/ishanp/.local/bin/kokoro-tts",
            "-",  # stdin
            output_path,
            "--model", MODEL_PATH,
            "--voices", VOICES_PATH,
            "--voice", voice
        ], input=text, text=True, capture_output=True, timeout=30)
        
        if result.returncode == 0:
            return True
        else:
            print(f"❌ Failed: {text[:40]}... - {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {text[:40]}... - {e}")
        return False

def create_high_priority_static():
    """Generate the most important static messages"""
    print("\n🎯 Generating High-Priority Static Messages...")
    
    static_messages = {
        # Core workout flow
        "welcome": "Welcome to the Iron Temple. Let's begin your workout.",
        "phase1_ramp": "Phase 1: RAMP Warmup. Mobilize and Potentiate.",
        "warmup_complete": "Warmup complete. Prepare for the work.",
        "workout_complete": "Workout complete. Great job today.",
        
        # Timing commands
        "ten_seconds": "Ten seconds",
        "rest": "Rest",
        "go": "Go",
        
        # Status messages
        "workout_paused": "Workout paused",
        "resuming": "Resuming",
        "round_complete": "Round complete",
        
        # Exercise transitions
        "ready_next": "Get ready for the next exercise. 3, 2, 1, Go.",
        "transition": "Transition to the next exercise.",
        
        # CNS/Mental state
        "engaging_cns": "Engaging Central Nervous System.",
        "neural_drive_active": "Neural drive active.",
        "focus_extend": "Focus is low. Extending warm-up.",
    }
    
    generated_count = 0
    total_count = len(static_messages)
    
    for filename, text in static_messages.items():
        output_file = f"{CACHE_DIR}/static/{filename}.wav"
        print(f"  🎤 {filename}: '{text}'")
        
        if generate_audio_file(text, output_file):
            file_size = os.path.getsize(output_file)
            generated_count += 1
            print(f"    ✅ Generated ({file_size} bytes)")
        else:
            print(f"    ❌ Failed")
    
    print(f"\n📊 Static messages: {generated_count}/{total_count}")
    return generated_count

def create_priority_exercises():
    """Generate audio for the most common exercises"""
    print("\n💪 Generating Priority Exercise Announcements...")
    
    # Top 10 most common exercises
    common_exercises = [
        "Push-Ups", "Squats", "Planks", "Mountain Climbers", "Burpees",
        "Pull-Ups", "Lunges", "Jumping Jacks", "Crunches", "High Knees"
    ]
    
    generated_count = 0
    
    for exercise in common_exercises:
        print(f"  🎯 {exercise}")
        
        # Generate "Perform [exercise]"
        perform_file = f"{CACHE_DIR}/exercises/perform_{exercise.lower().replace(' ', '_')}.wav"
        perform_text = f"Perform {exercise}"
        
        # Generate "Get ready for [exercise]. 3, 2, 1, Go."
        ready_file = f"{CACHE_DIR}/exercises/ready_{exercise.lower().replace(' ', '_')}.wav"
        ready_text = f"Get ready for {exercise}. 3, 2, 1, Go."
        
        success_count = 0
        
        if generate_audio_file(perform_text, perform_file):
            success_count += 1
            print(f"    ✅ Perform variant")
        
        if generate_audio_file(ready_text, ready_file):
            success_count += 1
            print(f"    ✅ Ready variant")
        
        generated_count += success_count
    
    print(f"\n📊 Exercise variants: {generated_count}/{len(common_exercises)*2}")
    return generated_count

def create_common_combinations():
    """Generate common message combinations"""
    print("\n🔄 Generating Common Message Combinations...")
    
    combinations = {
        # Workout start variations
        "workout_start_push": "Welcome to your PUSH workout. Let's build strength.",
        "workout_start_legs": "Welcome to your LEGS workout. Time to power up.",
        "workout_start_pull": "Welcome to your PULL workout. Back to basics.",
        "workout_start_core": "Welcome to your CORE workout. Stability is key.",
        
        # Common sequences
        "rest_continue": "Rest complete. Continue to the next exercise.",
        "set_complete": "Set complete. Well done.",
        "next_round": "Next round. Maintain your form.",
        "finish_session": "Session complete. Excellent work today.",
        
        # Motivational messages
        "great_job": "Great job! Keep pushing.",
        "keep_going": "Keep going. You're doing excellent.",
        "almost_there": "Almost there. Final push.",
        "well_done": "Well done! Outstanding performance.",
    }
    
    generated_count = 0
    total_count = len(combinations)
    
    for filename, text in combinations.items():
        output_file = f"{CACHE_DIR}/common/{filename}.wav"
        print(f"  🎵 {filename}: '{text[:50]}...'")
        
        if generate_audio_file(text, output_file):
            file_size = os.path.getsize(output_file)
            generated_count += 1
            print(f"    ✅ Generated ({file_size} bytes)")
        else:
            print(f"    ❌ Failed")
    
    print(f"\n📊 Common combinations: {generated_count}/{total_count}")
    return generated_count

def create_voice_lookup():
    """Create a lookup table for quick audio file access"""
    print("\n📝 Creating Voice Lookup Table...")
    
    lookup = {
        "voice": VOICE,
        "cache_version": "1.0-priority",
        "description": "Priority voice cache for low-latency playback",
        "files": {}
    }
    
    # Scan all generated files
    for root, dirs, files in os.walk(CACHE_DIR):
        for file in files:
            if file.endswith('.wav'):
                filepath = os.path.join(root, file)
                relative_path = filepath.replace(CACHE_DIR + "/", "")
                filename_base = file[:-4]  # Remove .wav
                
                lookup["files"][filename_base] = {
                    "path": relative_path,
                    "size": os.path.getsize(filepath)
                }
    
    # Add common lookup patterns
    lookup["patterns"] = {
        "welcome": "static/welcome.wav",
        "phase1": "static/phase1_ramp.wav", 
        "warmup_done": "static/warmup_complete.wav",
        "workout_done": "static/workout_complete.wav",
        "ten_seconds": "static/ten_seconds.wav",
        "rest": "static/rest.wav",
        "go": "static/go.wav",
        "paused": "static/workout_paused.wav",
        "resuming": "static/resuming.wav",
        "round_done": "static/round_complete.wav",
        "ready_next": "static/ready_next.wav",
        "transition": "static/transition.wav",
        "engaging_cns": "static/engaging_cns.wav",
        "neural_active": "static/neural_drive_active.wav",
        "focus_extend": "static/focus_extend.wav",
    }
    
    # Save lookup table
    lookup_file = f"{CACHE_DIR}/voice_lookup.json"
    with open(lookup_file, 'w') as f:
        json.dump(lookup, f, indent=2)
    
    print(f"✅ Voice lookup created: {lookup_file}")
    print(f"📊 Indexed files: {len(lookup['files'])}")
    
    return lookup

def generate_summary():
    """Generate cache summary"""
    print("\n📊 PRIORITY CACHE SUMMARY")
    print("=" * 50)
    
    total_files = 0
    total_size = 0
    
    for root, dirs, files in os.walk(CACHE_DIR):
        wav_files = [f for f in files if f.endswith('.wav')]
        total_files += len(wav_files)
        
        for file in wav_files:
            filepath = os.path.join(root, file)
            total_size += os.path.getsize(filepath)
    
    print(f"🎤 Voice: {VOICE}")
    print(f"📁 Cache: {CACHE_DIR}")
    print(f"📄 Files: {total_files}")
    print(f"💾 Size: {total_size:,} bytes ({total_size/1024/1024:.1f} MB)")
    
    print(f"\n🎯 PRIORITY BENEFITS:")
    print(f"   • Instant playback for common workout messages")
    print(f"   • No TTS generation delay for basic commands")
    print(f"   • Fast exercise announcements for 10 common exercises")
    print(f"   • Pre-generated motivational and status messages")
    print(f"   • Smooth workout flow without audio delays")
    
    print(f"\n🚀 READY FOR INTEGRATION!")

def main():
    """Main priority cache generation"""
    print("🎯 WORKOUT FACTORY PRIORITY TTS CACHE")
    print("=" * 50)
    print(f"🎤 Voice: {VOICE} (Male)")
    print(f"🎯 Focus: Low-latency playback for common messages")
    
    # Create cache structure
    ensure_cache_dir()
    
    # Generate in priority order
    static_count = create_high_priority_static()
    exercise_count = create_priority_exercises()
    common_count = create_common_combinations()
    
    # Create lookup and summary
    lookup = create_voice_lookup()
    generate_summary()
    
    total_generated = static_count + exercise_count + common_count
    print(f"\n🎉 SUCCESS! Generated {total_generated} priority audio files!")
    print(f"📁 Cache ready at: {CACHE_DIR}")

if __name__ == "__main__":
    main()