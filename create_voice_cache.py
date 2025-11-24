#!/usr/bin/env python3
"""
Comprehensive TTS Cache Generator for Workout Factory
Pre-generates all common workout audio files for instant playback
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
    
    # Create subdirectories for organized caching
    subdirs = ["static", "exercises", "contexts", "phases"]
    for subdir in subdirs:
        os.makedirs(f"{CACHE_DIR}/{subdir}", exist_ok=True)
    
    print(f"✅ Cache directory created: {CACHE_DIR}")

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
        ], input=text, text=True, capture_output=True, timeout=60)
        
        if result.returncode == 0:
            return True
        else:
            print(f"❌ Failed to generate: {text[:50]}... - {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Exception generating audio for '{text[:50]}...': {e}")
        return False

def create_static_messages():
    """Pre-generate all static workout messages"""
    print("\n🎤 Generating Static Workout Messages...")
    
    static_messages = {
        "welcome_temple": "Welcome to the Iron Temple. Today's focus is on building strength and power. Let's begin with our systematic approach.",
        "phase1_ramp": "Phase 1: RAMP Warmup. Mobilize and Potentiate. Activate your nervous system for peak performance.",
        "warmup_complete": "Warmup complete. Prepare for the work. Your muscles are ready, your mind is focused.",
        "workout_complete": "Workout complete. Beginning Decompression. Great work today, you pushed your limits.",
        "session_terminated": "Session terminated. Well done. Recovery begins now.",
        
        "ten_seconds": "Ten seconds",
        "rest": "Rest",
        
        "workout_paused": "Workout paused. Take your time, catch your breath.",
        "resuming": "Resuming. Back to work.",
        
        "engaging_cns": "Engaging Central Nervous System. Prepare for maximum activation.",
        "neural_drive_active": "Neural drive active. Focus is sharp.",
        "focus_extend_warmup": "Focus is low. We will extend the warm-up to ensure proper preparation.",
        
        "round_complete": "Round complete. Excellent execution.",
        "transition_ready": "Get ready for the next exercise. 3, 2, 1, Go.",
    }
    
    generated_count = 0
    for filename, text in static_messages.items():
        output_file = f"{CACHE_DIR}/static/{filename}.wav"
        print(f"  Generating: {filename}")
        
        if generate_audio_file(text, output_file):
            generated_count += 1
            file_size = os.path.getsize(output_file)
            print(f"    ✅ {filename}.wav ({file_size} bytes)")
        else:
            print(f"    ❌ Failed: {filename}")
    
    print(f"\n📊 Static messages: {generated_count}/{len(static_messages)} generated")
    return generated_count

def create_exercise_announcements():
    """Generate announcements for common exercise types"""
    print("\n💪 Generating Exercise Announcements...")
    
    # Common exercise names from workout data
    common_exercises = [
        "Push-Ups", "Barbell Bench Press", "Ring Dips", "Pull-Ups", "Chin-Ups",
        "Squats", "Deadlifts", "Lunges", "Planks", "Mountain Climbers",
        "Jumping Jacks", "Burpees", "High Knees", "Russian Twists", "Crunches",
        "Dumbbell Rows", "Overhead Press", "Bicep Curls", "Tricep Dips", "Leg Raises"
    ]
    
    generated_count = 0
    for exercise in common_exercises:
        # "Perform [exercise]"
        perform_file = f"{CACHE_DIR}/exercises/perform_{exercise.lower().replace(' ', '_')}.wav"
        perform_text = f"Perform {exercise}"
        
        # "Get ready for [exercise]. 3, 2, 1, Go."
        ready_file = f"{CACHE_DIR}/exercises/ready_{exercise.lower().replace(' ', '_')}.wav"
        ready_text = f"Get ready for {exercise}. 3, 2, 1, Go."
        
        # "Transition to [exercise]"
        transition_file = f"{CACHE_DIR}/exercises/transition_{exercise.lower().replace(' ', '_')}.wav"
        transition_text = f"Transition to {exercise}"
        
        print(f"  Generating: {exercise}")
        
        # Generate all 3 variants
        success_count = 0
        if generate_audio_file(perform_text, perform_file):
            success_count += 1
        if generate_audio_file(ready_text, ready_file):
            success_count += 1
        if generate_audio_file(transition_text, transition_file):
            success_count += 1
        
        generated_count += success_count
        print(f"    ✅ {success_count}/3 variants generated")
    
    print(f"\n📊 Exercise variants: {generated_count}/{len(common_exercises)*3} generated")
    return generated_count

def create_context_messages():
    """Generate messages for different contexts and modes"""
    print("\n🎯 Generating Context and Mode Messages...")
    
    # Focus types
    focus_types = ["PUSH", "PULL_NO_BAR", "LEGS", "CORE_AND_CARDIO"]
    
    # Intensity modes
    intensity_modes = ["Recovery", "Maintenance", "Progressive Overload", "Light Double Session"]
    
    # Locations
    locations = ["HOME", "PARK", "GYM"]
    
    generated_count = 0
    
    # Welcome messages with different contexts
    welcome_template = "Welcome to your {location} workout. Today's focus is {focus}. Mode: {intensity}."
    
    for location in locations:
        for focus in focus_types:
            for intensity in intensity_modes:
                filename = f"welcome_{location.lower()}_{focus.lower()}_{intensity.lower().replace(' ', '_')}"
                output_file = f"{CACHE_DIR}/contexts/{filename}.wav"
                
                text = welcome_template.format(
                    location=location,
                    focus=focus.replace('_', ' '),
                    intensity=intensity
                )
                
                print(f"  Generating: {location} - {focus} - {intensity}")
                
                if generate_audio_file(text, output_file):
                    generated_count += 1
    
    print(f"\n📊 Context messages: {generated_count}/{len(locations)*len(focus_types)*len(intensity_modes)} generated")
    return generated_count

def create_phase_messages():
    """Generate round and phase progression messages"""
    print("\n🔄 Generating Round and Phase Messages...")
    
    generated_count = 0
    
    # Round messages (1-10)
    for round_num in range(1, 11):
        filename = f"round_{round_num}"
        output_file = f"{CACHE_DIR}/phases/{filename}.wav"
        text = f"Round {round_num}"
        
        print(f"  Generating: Round {round_num}")
        
        if generate_audio_file(text, output_file):
            generated_count += 1
    
    # Extended welcome for Phase 1
    phase1_file = f"{CACHE_DIR}/phases/phase_1_complete.wav"
    phase1_text = "Phase 1 complete. Ready for Phase 2. Maintain your momentum."
    
    if generate_audio_file(phase1_text, phase1_file):
        generated_count += 1
    
    print(f"\n📊 Phase messages: {generated_count}/11 generated")
    return generated_count

def create_voice_index():
    """Create an index file mapping text to audio files"""
    print("\n📝 Creating Voice Index...")
    
    index = {
        "voice": VOICE,
        "cache_version": "1.0",
        "files": {}
    }
    
    # Scan cache directory and index all generated files
    for root, dirs, files in os.walk(CACHE_DIR):
        for file in files:
            if file.endswith('.wav'):
                filepath = os.path.join(root, file)
                relative_path = filepath.replace(CACHE_DIR + "/", "")
                
                # Read the first few bytes to identify (we'll store filename without .wav)
                filename_base = file[:-4]  # Remove .wav extension
                
                index["files"][filename_base] = {
                    "path": relative_path,
                    "size": os.path.getsize(filepath)
                }
    
    # Save index
    index_file = f"{CACHE_DIR}/voice_index.json"
    with open(index_file, 'w') as f:
        json.dump(index, f, indent=2)
    
    print(f"✅ Voice index created: {index_file}")
    print(f"📊 Total indexed files: {len(index['files'])}")
    
    return index

def generate_cache_summary():
    """Generate a summary of the cache creation"""
    print("\n📊 CACHE CREATION SUMMARY")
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
    print(f"📁 Cache Directory: {CACHE_DIR}")
    print(f"📄 Total Audio Files: {total_files}")
    print(f"💾 Total Size: {total_size:,} bytes ({total_size/1024/1024:.1f} MB)")
    
    # Show directory structure
    print(f"\n📂 Cache Structure:")
    for root, dirs, files in os.walk(CACHE_DIR):
        level = root.replace(CACHE_DIR, '').count(os.sep)
        indent = ' ' * 2 * level
        folder_name = os.path.basename(root) if level > 0 else 'voice_cache'
        print(f"{indent}📁 {folder_name}/")
        
        subindent = ' ' * 2 * (level + 1)
        wav_files = [f for f in files if f.endswith('.wav')]
        if wav_files:
            print(f"{subindent}🎵 {len(wav_files)} audio files")
    
    print(f"\n✅ Cache creation complete!")
    print(f"🚀 All audio files are ready for instant playback!")

def main():
    """Main cache generation process"""
    print("🎯 WORKOUT FACTORY TTS CACHE GENERATOR")
    print("=" * 50)
    print(f"Voice: {VOICE}")
    print(f"Model: {MODEL_PATH}")
    print(f"Cache: {CACHE_DIR}")
    
    # Setup
    ensure_cache_dir()
    
    # Generate all audio categories
    static_count = create_static_messages()
    exercise_count = create_exercise_announcements()
    context_count = create_context_messages()
    phase_count = create_phase_messages()
    
    # Create index and summary
    create_voice_index()
    generate_cache_summary()
    
    total_generated = static_count + exercise_count + context_count + phase_count
    print(f"\n🎉 SUCCESS! Generated {total_generated} audio files for instant playback!")

if __name__ == "__main__":
    main()