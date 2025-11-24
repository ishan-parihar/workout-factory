#!/usr/bin/env python3
"""
Comprehensive Trainer Voice Cache Generator
Caches every single exercise name and trainer explanation for authentic trainer experience.
"""

import subprocess
import os
import sys
import json
sys.path.append('/home/ishanp/Documents/GitHub/Workout-Factory')

from domains.bio_physio.workout.modules.anatomy import Anatomy
from domains.bio_physio.workout.modules.context import Context

def generate_comprehensive_trainer_cache():
    """Generate complete trainer voice cache including all exercises and explanations."""
    
    model_path = "/home/ishanp/Documents/GitHub/Workout-Factory/kokoro-v1.0.int8.onnx"
    voices_path = "/home/ishanp/Documents/GitHub/Workout-Factory/voices-v1.0.bin"
    cache_dir = "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache"
    voice = "am_adam"
    
    # Initialize anatomy module
    anatomy = Anatomy()
    
    # Master list of all trainer messages to cache
    all_trainer_messages = {}
    
    print("🎯 GENERATING COMPREHENSIVE TRAINER VOICE CACHE")
    print("=" * 60)
    
    # 1. Main Exercise Announcements
    print("\n📍 MAIN EXERCISES:")
    print("-" * 30)
    
    main_exercises = anatomy.EXERCISE_DB
    for ex in main_exercises:
        exercise_name = ex['name']
        why = ex['why']
        
        # Create trainer announcements for this exercise
        announcements = {
            # Basic exercise announcements
            f"perform_{exercise_name.lower().replace(' ', '_').replace('(', '').replace(')', '').replace('/', '_').replace('-', '_').replace(',', '')}": f"Perform {exercise_name}.",
            f"ready_{exercise_name.lower().replace(' ', '_').replace('(', '').replace(')', '').replace('/', '_').replace('-', '_').replace(',', '')}": f"Get ready for {exercise_name}.",
            f"transition_{exercise_name.lower().replace(' ', '_').replace('(', '').replace(')', '').replace('/', '_').replace('-', '_').replace(',', '')}": f"Transition to {exercise_name}.",
            
            # Trainer explanations
            f"explain_{exercise_name.lower().replace(' ', '_').replace('(', '').replace(')', '').replace('/', '_').replace('-', '_').replace(',', '')}": f"{exercise_name}: {why}",
            
            # Motivational coaching for this exercise
            f"coach_{exercise_name.lower().replace(' ', '_').replace('(', '').replace(')', '').replace('/', '_').replace('-', '_').replace(',', '')}": f"{exercise_name}. Execute with perfect form and control.",
        }
        
        all_trainer_messages.update(announcements)
        print(f"   📝 {exercise_name}")
    
    # 2. Warmup Exercises
    print("\n🔥 WARMUP EXERCISES:")
    print("-" * 30)
    
    for focus in ['PUSH', 'PULL', 'LEGS', 'CORE_AND_CARDIO']:
        print(f"   📍 {focus}")
        warmup = anatomy.get_warmup(focus, Context.GYM)
        
        for ex in warmup:
            exercise_name = ex['name']
            why = ex['why']
            
            announcements = {
                # Warmup announcements
                f"warmup_{focus.lower()}_{exercise_name.lower().replace(' ', '_').replace('/', '_').replace('-', '_').replace(',', '')}": f"Warmup with {exercise_name}.",
                f"explain_warmup_{exercise_name.lower().replace(' ', '_').replace('/', '_').replace('-', '_').replace(',', '')}": f"{exercise_name}: {why}",
                
                # Transition to warmup
                f"transition_warmup_{exercise_name.lower().replace(' ', '_').replace('/', '_').replace('-', '_').replace(',', '')}": f"Transition to warmup: {exercise_name}.",
            }
            
            all_trainer_messages.update(announcements)
            print(f"      • {exercise_name}")
    
    # 3. Cooldown Exercises
    print("\n❄️ COOLDOWN EXERCISES:")
    print("-" * 30)
    
    for focus in ['PUSH', 'PULL', 'LEGS', 'CORE_AND_CARDIO']:
        print(f"   📍 {focus}")
        cooldown = anatomy.get_cooldown(focus)
        
        for ex in cooldown:
            exercise_name = ex['name']
            why = ex['why']
            
            announcements = {
                # Cooldown announcements
                f"cooldown_{focus.lower()}_{exercise_name.lower().replace(' ', '_').replace(' ', '_').replace('-', '_').replace(',', '')}": f"Cooldown with {exercise_name}.",
                f"explain_cooldown_{exercise_name.lower().replace(' ', '_').replace(' ', '_').replace('-', '_').replace(',', '')}": f"{exercise_name}: {why}",
                
                # Transition to cooldown
                f"transition_cooldown_{exercise_name.lower().replace(' ', '_').replace(' ', '_').replace('-', '_').replace(',', '')}": f"Transition to cooldown: {exercise_name}.",
            }
            
            all_trainer_messages.update(announcements)
            print(f"      • {exercise_name}")
    
    # 4. Generic Trainer Coaching Messages
    print("\n🎯 GENERIC TRAINER COACHING:")
    print("-" * 30)
    
    generic_coaching = {
        # Exercise form cues
        "focus_form": "Focus on form over speed. Quality beats quantity.",
        "control_movement": "Control the movement. No momentum cheating.",
        "full_range": "Use full range of motion. No partial reps.",
        "breath_control": "Breathe steadily. In on effort, out on release.",
        "mind_muscle": "Feel the target muscles working.",
        "progressive_overload": "Progressive overload. Push your limits safely.",
        
        # Safety and awareness
        "listen_body": "Listen to your body. Adjust if anything hurts.",
        "modify_exercise": "Modify the exercise if you need to. That's smart training.",
        "rest_needed": "If you need rest, take it. Recovery is part of training.",
        "form_first": "Form first, intensity second. Build strength safely.",
        
        # Motivational coaching
        "push_limits": "Push your limits today, but respect your boundaries.",
        "strong_finish": "Strong finish. You're stronger than you think.",
        "consistent_effort": "Consistent effort builds consistent results.",
        "embrace_discomfort": "Embrace the discomfort. That's where growth happens.",
        "trust_process": "Trust the process. Every rep counts.",
        "champion_mindset": "Champions are made in the difficult moments.",
        
        # Technical coaching
        "tempo_control": "Control your tempo. Slow and controlled.",
        "core_stability": "Brace your core. Stability creates strength.",
        "joint_alignment": "Watch your joint alignment. Protect your body.",
        "muscle_contraction": "Squeeze and contract the target muscles.",
        "symmetrical_loading": "Maintain symmetrical loading. Balance is key.",
        
        # Recovery and mindset
        "recovery_active": "Recovery is when the magic happens. Embrace it.",
        "hydration_reminder": "Stay hydrated. Water is performance.",
        "mental_focus": "Mental focus equals physical performance.",
        "present_moment": "Stay present in the moment. One rep at a time.",
        
        # Advanced coaching
        "progressive_tension": "Build progressive tension throughout the set.",
        "neurological_firing": "Fire those neurological patterns. Make it crisp.",
        "biomechanical_efficiency": "Move with biomechanical efficiency.",
        "kinetic_chain": "Think kinetic chain. Everything connects.",
        
        # Session management
        "session_flow": "Flow with the session. Let your body guide you.",
        "energy_conservation": "Conserve energy between exercises.",
        "recovery_strategy": "Your recovery strategy is as important as your training.",
        "session_complete": "Session complete. Outstanding effort today.",
    }
    
    all_trainer_messages.update(generic_coaching)
    
    print(f"   📝 {len(generic_coaching)} generic coaching messages")
    
    print(f"\n📊 TOTAL TRAINER MESSAGES TO CACHE: {len(all_trainer_messages)}")
    
    # Generate all the audio files
    generated_count = 0
    failed_count = 0
    
    print("\n🎤 GENERATING AUDIO FILES:")
    print("-" * 40)
    
    for filename, message in all_trainer_messages.items():
        output_path = f"{cache_dir}/comprehensive/{filename}.wav"
        
        # Create directory if it doesn't exist
        os.makedirs(f"{cache_dir}/comprehensive", exist_ok=True)
        
        # Skip if already exists and has content
        if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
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
    
    print(f"\n📊 GENERATION RESULTS:")
    print(f"   ✅ Generated: {generated_count}")
    print(f"   ❌ Failed: {failed_count}")
    
    # Update voice lookup
    update_comprehensive_voice_lookup(all_trainer_messages)
    
    return generated_count, failed_count

def update_comprehensive_voice_lookup(trainer_messages):
    """Update voice lookup with comprehensive trainer messages."""
    cache_dir = "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache"
    lookup_file = f"{cache_dir}/comprehensive_voice_lookup.json"
    
    # Create comprehensive lookup
    lookup = {
        "voice": "am_adam",
        "cache_version": "2.0-comprehensive",
        "description": "Comprehensive trainer voice cache for complete workout experience",
        "total_messages": len(trainer_messages),
        "categories": {
            "main_exercises": 0,
            "warmup_exercises": 0,
            "cooldown_exercises": 0,
            "generic_coaching": len([k for k in trainer_messages.keys() if not any(x in k for x in ['perform_', 'ready_', 'transition_', 'explain_', 'coach_', 'warmup_', 'cooldown_'])])
        },
        "files": {},
        "patterns": {}
    }
    
    # Add all files to lookup
    for filename in trainer_messages.keys():
        lookup["files"][filename] = {
            "path": f"comprehensive/{filename}.wav",
            "message": trainer_messages[filename]
        }
        lookup["patterns"][filename] = f"comprehensive/{filename}.wav"
    
    # Count by categories
    for filename in trainer_messages.keys():
        if any(x in filename for x in ['perform_', 'ready_', 'transition_', 'explain_', 'coach_']):
            if 'warmup_' in filename or 'cooldown_' in filename:
                if 'warmup_' in filename:
                    lookup["categories"]["warmup_exercises"] += 1
                else:
                    lookup["categories"]["cooldown_exercises"] += 1
            else:
                lookup["categories"]["main_exercises"] += 1
    
    # Save lookup
    with open(lookup_file, 'w') as f:
        json.dump(lookup, f, indent=2)
    
    print(f"✅ Updated comprehensive voice lookup: {lookup_file}")

def main():
    """Generate comprehensive trainer voice cache."""
    print("🏋️ COMPREHENSIVE TRAINER VOICE CACHE GENERATOR")
    print("🎯 Ensuring authentic trainer experience for every workout")
    print("=" * 65)
    
    generated_count, failed_count = generate_comprehensive_trainer_cache()
    
    print("\n" + "=" * 65)
    print("🎉 COMPREHENSIVE TRAINER CACHE GENERATION COMPLETE!")
    print(f"📁 Generated {generated_count} trainer voice files")
    print(f"❌ Failed {failed_count} files")
    
    if failed_count == 0:
        print("\n✅ SUCCESS: Complete trainer experience ready!")
        print("🎯 Now every exercise and trainer explanation is cached")
        print("⚡ Ultra-low latency for authentic trainer interaction")
        print("🏋️ Professional coaching throughout entire workout session")
    else:
        print(f"\n⚠️  Some files failed to generate. Check the errors above.")
    
    return generated_count > 0

if __name__ == "__main__":
    main()