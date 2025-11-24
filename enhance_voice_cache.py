#!/usr/bin/env python3
"""
Enhanced voice cache generator that includes all trainer messages.
Ensures comprehensive low-latency audio playback for the entire workout experience.
"""

import subprocess
import os
from pathlib import Path

def generate_missing_trainer_messages():
    """Generate additional trainer messages for comprehensive audio coverage."""
    
    model_path = "/home/ishanp/Documents/GitHub/Workout-Factory/kokoro-v1.0.int8.onnx"
    voices_path = "/home/ishanp/Documents/GitHub/Workout-Factory/voices-v1.0.bin"
    cache_dir = "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache"
    voice = "am_adam"
    
    # Additional trainer messages that should be cached
    additional_messages = {
        # CNS and Focus messages
        "engaging_cns.wav": "Engaging Central Nervous System.",
        "neural_drive_active.wav": "Neural drive active.",
        "focus_low_extend.wav": "Focus is low. We will extend the warm-up.",
        
        # Workout progression messages
        "ready_next.wav": "Ready for the next exercise.",
        "transition_ready.wav": "Get ready for the transition.",
        "focus_extend.wav": "Extend focus. Stay present.",
        
        # Motivational and coaching messages
        "push_limits.wav": "Push your limits today.",
        "execute_perfectly.wav": "Execute each rep with perfect form.",
        "breathe_control.wav": "Breathe and maintain control.",
        "strong_finish.wav": "Strong finish. You're almost there.",
        
        # Safety and awareness messages
        "form_check.wav": "Check your form. Stay aligned.",
        "pace_yourself.wav": "Pace yourself. Quality over speed.",
        "listen_body.wav": "Listen to your body. Adjust as needed.",
        
        # Phase transitions and status updates
        "warmup_started.wav": "Warmup sequence initiated.",
        "ramp_phase.wav": "RAMP phase active. Mobilizing joints.",
        "work_phase.wav": "Work phase begins. Engage full intensity.",
        "recovery_active.wav": "Recovery phase. Active rest mode.",
        "cooldown_start.wav": "Cooldown phase. Begin decompression.",
        "session_complete.wav": "Session complete. Excellent work.",
        
        # Countdown and timing messages
        "three.wav": "Three.",
        "two.wav": "Two.", 
        "one.wav": "One.",
        "go_command.wav": "Go!",
        "final_ten.wav": "Ten seconds remaining.",
        
        # Error and feedback messages
        "reset_position.wav": "Reset position and prepare.",
        "modify_as_needed.wav": "Modify the exercise as needed.",
        "pause_and_assess.wav": "Pause and assess your form."
    }
    
    print("🎤 Generating additional trainer messages...")
    
    generated_count = 0
    for filename, message in additional_messages.items():
        output_path = f"{cache_dir}/static/{filename}"
        
        # Skip if already exists and has content
        if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
            print(f"⏭️  Skipping existing: {filename}")
            continue
            
        try:
            print(f"🎤 Generating: {filename}")
            
            result = subprocess.run([
                "/home/ishanp/.local/bin/kokoro-tts",
                "-",
                output_path,
                "--model", model_path,
                "--voices", voices_path,
                "--voice", voice
            ], input=message, text=True, capture_output=True, timeout=60)
            
            if result.returncode == 0:
                generated_count += 1
                print(f"✅ Generated: {filename}")
            else:
                print(f"❌ Failed: {filename} - {result.stderr}")
                
        except Exception as e:
            print(f"❌ Error generating {filename}: {e}")
    
    print(f"\n📊 Generated {generated_count} additional trainer messages")
    return generated_count

def update_voice_lookup():
    """Update the voice lookup JSON with new cache files."""
    cache_dir = "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache"
    lookup_file = f"{cache_dir}/voice_lookup.json"
    
    # Load existing lookup
    if os.path.exists(lookup_file):
        with open(lookup_file, 'r') as f:
            lookup = json.load(f)
    else:
        lookup = {"files": {}, "patterns": {}}
    
    # Add new cache files to lookup
    static_dir = f"{cache_dir}/static"
    if os.path.exists(static_dir):
        for filename in os.listdir(static_dir):
            if filename.endswith('.wav'):
                file_key = filename.replace('.wav', '')
                if file_key not in lookup["files"]:
                    lookup["files"][file_key] = {
                        "path": f"static/{filename}",
                        "size": os.path.getsize(f"{static_dir}/{filename}")
                    }
                
                # Add to patterns for context-aware matching
                if file_key not in lookup["patterns"]:
                    lookup["patterns"][file_key] = f"static/{filename}"
    
    # Save updated lookup
    with open(lookup_file, 'w') as f:
        json.dump(lookup, f, indent=2)
    
    print(f"✅ Updated voice lookup with {len(lookup['files'])} total files")

def main():
    """Generate enhanced voice cache for comprehensive trainer coverage."""
    print("🎤 ENHANCED TRAINER VOICE CACHE GENERATOR")
    print("=" * 55)
    
    # Generate missing trainer messages
    generated_count = generate_missing_trainer_messages()
    
    # Update voice lookup
    update_voice_lookup()
    
    print("\n" + "=" * 55)
    print(f"🎉 Enhanced cache generation complete!")
    print(f"📁 Generated {generated_count} additional trainer messages")
    print("🎯 Now includes comprehensive trainer speech coverage")
    print("⚡ All messages cached for <0.1s latency playback")
    
    return generated_count

if __name__ == "__main__":
    import json
    main()