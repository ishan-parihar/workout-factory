#!/usr/bin/env python3
"""
Comprehensive Test for Complete Trainer Voice Experience
Tests that every exercise and trainer message is cached and working.
"""

import sys
import os
import time
sys.path.append('/home/ishanp/Documents/GitHub/Workout-Factory')

def test_complete_exercise_coverage():
    """Test that all exercises are covered by the trainer voice system."""
    print("🎯 TESTING COMPLETE EXERCISE COVERAGE")
    print("=" * 50)
    
    try:
        from domains.bio_physio.workout.modules.anatomy import Anatomy
        from domains.bio_physio.workout.ui.voice import VoiceEngine
        from domains.bio_physio.workout.modules.context import Context
        
        anatomy = Anatomy()
        voice = VoiceEngine()
        
        # Get all exercises
        all_exercises = anatomy.EXERCISE_DB
        print(f"📊 Testing {len(all_exercises)} main exercises...")
        
        covered_exercises = 0
        missing_exercises = []
        
        for ex in all_exercises:
            exercise_name = ex['name']
            why = ex['why']
            
            # Test different trainer messages for this exercise
            test_messages = [
                f"Perform {exercise_name}.",
                f"Get ready for {exercise_name}.",
                f"Transition to {exercise_name}.",
                f"{exercise_name}: {why}",
                f"{exercise_name}. Execute with perfect form and control."
            ]
            
            exercise_covered = False
            for msg in test_messages:
                cached_path = voice._get_cached_audio_path(msg)
                if cached_path:
                    exercise_covered = True
                    break
            
            if exercise_covered:
                covered_exercises += 1
                print(f"✅ {exercise_name}")
            else:
                missing_exercises.append(exercise_name)
                print(f"❌ {exercise_name} - NO CACHE FOUND")
        
        print(f"\n📊 MAIN EXERCISE COVERAGE: {covered_exercises}/{len(all_exercises)} ({covered_exercises/len(all_exercises)*100:.1f}%)")
        
        # Test warmup exercises
        print(f"\n🔥 Testing warmup exercises...")
        warmup_exercises = []
        for focus in ['PUSH', 'PULL', 'LEGS', 'CORE_AND_CARDIO']:
            warmup = anatomy.get_warmup(focus, Context.GYM)
            for ex in warmup:
                warmup_exercises.append((focus, ex['name'], ex['why']))
        
        warmup_covered = 0
        for focus, name, why in warmup_exercises:
            test_msg = f"Warmup with {name}."
            cached_path = voice._get_cached_audio_path(test_msg)
            if cached_path:
                warmup_covered += 1
                print(f"✅ {focus} warmup: {name}")
            else:
                print(f"❌ {focus} warmup: {name} - NO CACHE")
        
        print(f"\n📊 WARMUP COVERAGE: {warmup_covered}/{len(warmup_exercises)} ({warmup_covered/len(warmup_exercises)*100:.1f}%)")
        
        # Test cooldown exercises
        print(f"\n❄️ Testing cooldown exercises...")
        cooldown_exercises = []
        for focus in ['PUSH', 'PULL', 'LEGS', 'CORE_AND_CARDIO']:
            cooldown = anatomy.get_cooldown(focus)
            for ex in cooldown:
                cooldown_exercises.append((focus, ex['name'], ex['why']))
        
        cooldown_covered = 0
        for focus, name, why in cooldown_exercises:
            test_msg = f"Cooldown with {name}."
            cached_path = voice._get_cached_audio_path(test_msg)
            if cached_path:
                cooldown_covered += 1
                print(f"✅ {focus} cooldown: {name}")
            else:
                print(f"❌ {focus} cooldown: {name} - NO CACHE")
        
        print(f"\n📊 COOLDOWN COVERAGE: {cooldown_covered}/{len(cooldown_exercises)} ({cooldown_covered/len(cooldown_exercises)*100:.1f}%)")
        
        # Overall coverage
        total_exercises = len(all_exercises) + len(warmup_exercises) + len(cooldown_exercises)
        total_covered = covered_exercises + warmup_covered + cooldown_covered
        
        print(f"\n🏆 OVERALL EXERCISE COVERAGE: {total_covered}/{total_exercises} ({total_covered/total_exercises*100:.1f}%)")
        
        return total_covered, total_exercises, missing_exercises
        
    except Exception as e:
        print(f"❌ Exercise coverage test failed: {e}")
        return 0, 0, []

def test_trainer_coaching_messages():
    """Test that trainer coaching messages are properly cached."""
    print("\n🎯 TESTING TRAINER COACHING MESSAGES")
    print("=" * 45)
    
    try:
        from domains.bio_physio.workout.ui.voice import VoiceEngine
        
        voice = VoiceEngine()
        
        # Test critical coaching messages
        coaching_messages = [
            "Focus on form over speed. Quality beats quantity.",
            "Control the movement. No momentum cheating.",
            "Use full range of motion. No partial reps.",
            "Breathe steadily. In on effort, out on release.",
            "Feel the target muscles working.",
            "Brace your core. Stability creates strength.",
            "Strong finish. You're almost there.",
            "Champions are made in the difficult moments.",
            "Recovery is when the magic happens. Embrace it.",
            "Session complete. Excellent work.",
            "Engaging Central Nervous System.",
            "Neural drive active."
        ]
        
        covered_coaching = 0
        for msg in coaching_messages:
            cached_path = voice._get_cached_audio_path(msg)
            if cached_path:
                covered_coaching += 1
                print(f"✅ {msg[:50]}...")
            else:
                print(f"❌ {msg[:50]}... - NO CACHE")
        
        print(f"\n📊 COACHING MESSAGES: {covered_coaching}/{len(coaching_messages)} ({covered_coaching/len(coaching_messages)*100:.1f}%)")
        
        return covered_coaching, len(coaching_messages)
        
    except Exception as e:
        print(f"❌ Coaching messages test failed: {e}")
        return 0, 0

def test_workout_flow_simulation():
    """Simulate the complete workout flow to test trainer integration."""
    print("\n🎯 SIMULATING COMPLETE WORKOUT FLOW")
    print("=" * 45)
    
    try:
        from domains.bio_physio.workout.modules.anatomy import Anatomy
        from domains.bio_physio.workout.ui.voice import VoiceEngine
        from domains.bio_physio.workout.modules.context import Context
        
        anatomy = Anatomy()
        voice = VoiceEngine()
        
        # Simulate a complete workout sequence
        print("🔥 Simulating PUSH workout...")
        
        # Welcome and setup
        welcome_msg = "Welcome to the Iron Temple. Today's focus is PUSH. Mode: Maintenance."
        phase_msg = "Phase 1: RAMP Warmup. Mobilize and Potentiate."
        
        welcome_cached = voice._get_cached_audio_path(welcome_msg)
        phase_cached = voice._get_cached_audio_path(phase_msg)
        
        print(f"  📢 Welcome: {'✅ CACHED' if welcome_cached else '❌ TTS'}")
        print(f"  📢 Phase 1: {'✅ CACHED' if phase_cached else '❌ TTS'}")
        
        # Warmup sequence
        warmup = anatomy.get_warmup('PUSH', Context.GYM)
        warmup_messages = []
        for ex in warmup:
            msg = f"Perform {ex['name']}"
            warmup_messages.append(msg)
        
        warmup_cached = sum(1 for msg in warmup_messages if voice._get_cached_audio_path(msg))
        print(f"  🔥 Warmup messages: {warmup_cached}/{len(warmup_messages)} cached")
        
        # Main exercises
        exercises = anatomy.get_exercises('PUSH', Context.GYM, 'Maintenance')
        exercise_messages = []
        for ex in exercises[:3]:  # Test first 3 exercises
            msgs = [
                f"Get ready for {ex['name']}. 3, 2, 1, Go.",
                f"{ex['name']}: {ex['why']}"
            ]
            exercise_messages.extend(msgs)
        
        exercise_cached = sum(1 for msg in exercise_messages if voice._get_cached_audio_path(msg))
        print(f"  💪 Exercise messages: {exercise_cached}/{len(exercise_messages)} cached")
        
        # Completion
        completion_msg = "Workout complete. Beginning Decompression."
        completion_cached = voice._get_cached_audio_path(completion_msg)
        print(f"  🏁 Completion: {'✅ CACHED' if completion_cached else '❌ TTS'}")
        
        # Overall workout flow coverage
        total_messages = 2 + len(warmup_messages) + len(exercise_messages) + 1
        cached_messages = (1 if welcome_cached else 0) + (1 if phase_cached else 0) + warmup_cached + exercise_cached + (1 if completion_cached else 0)
        
        coverage_percent = cached_messages / total_messages * 100 if total_messages > 0 else 0
        
        print(f"\n📊 WORKOUT FLOW COVERAGE: {cached_messages}/{total_messages} ({coverage_percent:.1f}%)")
        
        return cached_messages, total_messages, coverage_percent
        
    except Exception as e:
        print(f"❌ Workout flow simulation failed: {e}")
        return 0, 0, 0

def main():
    """Run comprehensive trainer voice experience tests."""
    print("🏋️ COMPREHENSIVE TRAINER VOICE EXPERIENCE TEST")
    print("🎯 Ensuring authentic trainer interaction throughout workout")
    print("=" * 65)
    
    # Test 1: Complete exercise coverage
    exercise_covered, total_exercises, missing_exercises = test_complete_exercise_coverage()
    
    # Test 2: Trainer coaching messages
    coaching_covered, total_coaching = test_trainer_coaching_messages()
    
    # Test 3: Workout flow simulation
    flow_covered, total_flow, flow_coverage = test_workout_flow_simulation()
    
    print("\n" + "=" * 65)
    print("🏆 COMPREHENSIVE TEST RESULTS:")
    print(f"📊 Exercise Coverage: {exercise_covered}/{total_exercises} ({exercise_covered/total_exercises*100:.1f}%)")
    print(f"📊 Coaching Coverage: {coaching_covered}/{total_coaching} ({coaching_covered/total_coaching*100:.1f}%)")
    print(f"📊 Flow Coverage: {flow_covered}/{total_flow} ({flow_coverage:.1f}%)")
    
    # Overall assessment
    overall_coverage = (exercise_covered + coaching_covered + flow_covered) / (total_exercises + total_coaching + total_flow) * 100
    
    print(f"\n🎯 OVERALL TRAINER EXPERIENCE COVERAGE: {overall_coverage:.1f}%")
    
    if overall_coverage >= 90:
        print("🎉 EXCELLENT! Comprehensive trainer experience ready!")
        print("✅ Users will feel like they're training with a professional coach")
        print("⚡ Ultra-low latency for authentic trainer interaction")
        print("🏋️ Complete exercise coverage with explanations and coaching")
    elif overall_coverage >= 75:
        print("👍 GOOD! Most trainer messages are cached")
        print("⚠️ Some messages may use TTS but experience is still good")
        print("🎯 Consider generating missing cache files")
    else:
        print("⚠️ PARTIAL COVERAGE: Many messages missing from cache")
        print("❌ Users may experience delays and less authentic experience")
        print("🔧 Recommend running comprehensive cache generation")
    
    if missing_exercises:
        print(f"\n📝 MISSING EXERCISES ({len(missing_exercises)}):")
        for ex in missing_exercises[:10]:  # Show first 10
            print(f"   - {ex}")
        if len(missing_exercises) > 10:
            print(f"   ... and {len(missing_exercises) - 10} more")
    
    return overall_coverage >= 75

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)