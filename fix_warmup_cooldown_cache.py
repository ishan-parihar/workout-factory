#!/usr/bin/env python3
"""
Missing Warm-up and Cool-down Exercise Cache Generator
Fixes the critical gap where warm-up/cool-down exercises weren't cached.
"""

import subprocess
import os
import sys
import json
sys.path.append('/home/ishanp/Documents/GitHub/Workout-Factory')

from domains.bio_physio.workout.modules.anatomy import Anatomy
from domains.bio_physio.workout.modules.context import Context

def generate_warmup_cooldown_cache():
    """Generate specific cache for warm-up and cool-down exercises."""
    
    model_path = "/home/ishanp/Documents/GitHub/Workout-Factory/kokoro-v1.0.int8.onnx"
    voices_path = "/home/ishanp/Documents/GitHub/Workout-Factory/voices-v1.0.bin"
    cache_dir = "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache"
    voice = "am_adam"
    
    # Initialize anatomy module
    anatomy = Anatomy()
    
    print("🔥 WARM-UP & COOL-DOWN CACHE GENERATOR")
    print("=" * 55)
    print("🚨 FIXING CRITICAL GAP: Missing warm-up/cool-down exercise cache")
    
    warmup_cooldown_messages = {}
    
    # 1. Generate warm-up exercise messages
    print("\n🔥 WARM-UP EXERCISES:")
    print("-" * 30)
    
    # Generate warm-up exercise messages for ALL contexts (HOME, PARK, GYM)
    contexts = [Context.HOME, Context.PARK, Context.GYM]
    processed_exercises = set()  # Avoid duplicate exercises
    
    for focus in ['PUSH', 'PULL', 'LEGS', 'CORE_AND_CARDIO']:
        print(f"📍 {focus}")
        
        # Collect all unique warmup exercises for this focus across all contexts
        all_warmup_exercises = []
        for context in contexts:
            print(f"   📍 {context.value}")
            warmup = anatomy.get_warmup(focus, context)
            
            # Add exercises if not already processed
            for ex in warmup:
                exercise_name = ex['name']
                if exercise_name not in processed_exercises:
                    all_warmup_exercises.append(ex)
                    processed_exercises.add(exercise_name)
        
        # Generate messages for unique exercises
        for ex in all_warmup_exercises:
            exercise_name = ex['name']
            why = ex['why']
            guide = ex.get('guide', '')
            
            # Create exercise name variations for filename
            clean_name = exercise_name.lower().replace('/', '_').replace(' ', '_').replace('-', '_').replace('(', '').replace(')', '').replace(',', '').replace('.', '')
            
            # Messages that main.py actually speaks for warmup
            messages = {
                # Perform message
                f"warmup_perform_{clean_name}": f"Perform {exercise_name}.",
                # Explanation message
                f"warmup_explain_{clean_name}": f"{exercise_name}: {why}",
                # Transition message (if needed)
                f"warmup_transition_{clean_name}": f"Transition to warmup: {exercise_name}.",
                # Coaching message (generic warmup coaching)
                f"warmup_coach_{clean_name}": f"{exercise_name}. Focus on form over speed. Quality beats quantity."
            }
            
            warmup_cooldown_messages.update(messages)
            print(f"   📝 {exercise_name}")
    
    # 2. Generate cool-down exercise messages
    print("\n❄️ COOL-DOWN EXERCISES:")
    print("-" * 30)
    
    for focus in ['PUSH', 'PULL', 'LEGS', 'CORE_AND_CARDIO']:
        print(f"📍 {focus}")
        cooldown = anatomy.get_cooldown(focus)
        
        for ex in cooldown:
            exercise_name = ex['name']
            why = ex['why']
            guide = ex.get('guide', '')
            
            # Create exercise name variations for filename
            clean_name = exercise_name.lower().replace('/', '_').replace(' ', '_').replace('-', '_').replace('(', '').replace(')', '').replace(',', '').replace('.', '')
            
            # Messages that main.py actually speaks for cooldown
            messages = {
                # Transition message
                f"cooldown_transition_{clean_name}": f"Transition to {exercise_name}.",
                # Explanation message
                f"cooldown_explain_{clean_name}": f"{exercise_name}: {why}",
                # Coaching message (generic cooldown coaching)
                f"cooldown_coach_{clean_name}": f"{exercise_name}. Recovery is when the magic happens. Embrace it."
            }
            
            warmup_cooldown_messages.update(messages)
            print(f"   📝 {exercise_name}")
    
    print(f"\n📊 TOTAL WARMUP/COOLDOWN MESSAGES TO CACHE: {len(warmup_cooldown_messages)}")
    
    # Generate all the audio files
    generated_count = 0
    failed_count = 0
    
    print("\n🎤 GENERATING WARMUP/COOLDOWN AUDIO FILES:")
    print("-" * 50)
    
    # Create warmup_cooldown directory
    warmup_dir = f"{cache_dir}/warmup_cooldown"
    os.makedirs(warmup_dir, exist_ok=True)
    
    for filename, message in warmup_cooldown_messages.items():
        output_path = f"{warmup_dir}/{filename}.wav"
        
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
                failed_count += 1
                print(f"❌ Failed: {filename} - {result.stderr}")
                
        except Exception as e:
            failed_count += 1
            print(f"❌ Error generating {filename}: {e}")
    
    print(f"\n📊 WARMUP/COOLDOWN GENERATION RESULTS:")
    print(f"   ✅ Generated: {generated_count}")
    print(f"   ❌ Failed: {failed_count}")
    
    # Update voice lookup
    update_warmup_cooldown_voice_lookup(warmup_cooldown_messages)
    
    return generated_count, failed_count, warmup_cooldown_messages

def update_warmup_cooldown_voice_lookup(trainer_messages):
    """Update voice lookup with warmup/cooldown trainer messages."""
    cache_dir = "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache"
    lookup_file = f"{cache_dir}/warmup_cooldown_voice_lookup.json"
    
    # Load existing comprehensive lookup if it exists
    comprehensive_lookup_file = f"{cache_dir}/comprehensive_voice_lookup.json"
    lookup = {"files": {}, "patterns": {}}
    
    if os.path.exists(comprehensive_lookup_file):
        try:
            with open(comprehensive_lookup_file, 'r') as f:
                existing_lookup = json.load(f)
                # Keep existing files
                lookup.update(existing_lookup)
        except Exception as e:
            print(f"Failed to load existing lookup: {e}")
    
    # Add warmup/cooldown files
    for filename in trainer_messages.keys():
        lookup["files"][filename] = {
            "path": f"warmup_cooldown/{filename}.wav",
            "message": trainer_messages[filename],
            "category": "warmup_cooldown"
        }
        lookup["patterns"][filename] = f"warmup_cooldown/{filename}.wav"
    
    # Save updated lookup
    with open(lookup_file, 'w') as f:
        json.dump(lookup, f, indent=2)
    
    print(f"✅ Updated warmup/cooldown voice lookup: {lookup_file}")
    print(f"📈 Total messages in lookup: {len(lookup['files'])}")

def main():
    """Generate missing warmup/cooldown cache."""
    print("🚨 URGENT: FIXING MISSING WARM-UP/COOL-DOWN EXERCISE CACHE")
    print("=" * 65)
    
    generated_count, failed_count, messages = generate_warmup_cooldown_cache()
    
    print("\n" + "=" * 65)
    print("🎉 WARM-UP/COOL-DOWN CACHE GENERATION COMPLETE!")
    print(f"📁 Generated {generated_count} warmup/cooldown voice files")
    print(f"❌ Failed {failed_count} files")
    
    if failed_count == 0:
        print("\n✅ SUCCESS: Warm-up and cool-down exercises now cached!")
        print("🎯 Users will hear proper trainer announcements during warm-up/cool-down")
        print("⚡ Ultra-low latency for warm-up and cool-down phases")
        print("🔥 Professional trainer experience throughout entire workout")
    else:
        print(f"\n⚠️  Some files failed to generate. Check the errors above.")
    
    # Show examples of what was cached
    print(f"\n📝 EXAMPLES OF CACHED MESSAGES:")
    for i, (filename, message) in enumerate(list(messages.items())[:5]):
        print(f"   {i+1}. {filename} → \"{message}\"")
    if len(messages) > 5:
        print(f"   ... and {len(messages) - 5} more messages")
    
    return generated_count > 0

if __name__ == "__main__":
    main()