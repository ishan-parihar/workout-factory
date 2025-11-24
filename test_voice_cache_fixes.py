#!/usr/bin/env python3
"""
Test Voice Cache Fixes (Lightweight Version)
Verifies that Shadow Boxing is properly cached without full VoiceEngine import.
"""

import sys
import os
import json
sys.path.append('/home/ishanp/Documents/GitHub/Workout-Factory')

from domains.bio_physio.workout.modules.anatomy import Anatomy
from domains.bio_physio.workout.modules.context import Context

def test_shadow_boxing_cache_files():
    """Test that Shadow Boxing cache files exist."""
    print("🔥 TESTING SHADOW BOXING CACHE FILES")
    print("=" * 50)
    
    cache_dir = "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache/warmup_cooldown"
    
    # Check if Shadow Boxing files exist
    shadow_boxing_files = [
        "warmup_perform_shadow_boxing.wav",
        "warmup_explain_shadow_boxing.wav", 
        "warmup_transition_shadow_boxing.wav",
        "warmup_coach_shadow_boxing.wav"
    ]
    
    print("📝 Checking Shadow Boxing cache files:")
    for filename in shadow_boxing_files:
        filepath = os.path.join(cache_dir, filename)
        if os.path.exists(filepath) and os.path.getsize(filepath) > 1000:
            size_kb = os.path.getsize(filepath) // 1024
            print(f"   ✅ {filename} ({size_kb} KB)")
        else:
            print(f"   ❌ {filename} - MISSING OR EMPTY")
    
    print()

def test_warmup_cooldown_lookup():
    """Test that Shadow Boxing is in the voice lookup."""
    print("📋 TESTING WARMUP/COOLDOWN VOICE LOOKUP")
    print("=" * 50)
    
    lookup_file = "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache/warmup_cooldown_voice_lookup.json"
    
    if not os.path.exists(lookup_file):
        print("   ❌ Voice lookup file missing!")
        return
    
    with open(lookup_file, 'r') as f:
        lookup = json.load(f)
    
    shadow_boxing_entries = []
    for filename, info in lookup['files'].items():
        if 'shadow_boxing' in filename:
            shadow_boxing_entries.append((filename, info))
    
    print(f"📝 Found {len(shadow_boxing_entries)} Shadow Boxing entries:")
    for filename, info in shadow_boxing_entries:
        print(f"   ✅ {filename}")
        print(f"      Message: {info['message']}")
        print(f"      Path: {info['path']}")
        print()
    
    if len(shadow_boxing_entries) == 0:
        print("   ❌ No Shadow Boxing entries found in lookup!")
    
    print(f"📊 Total entries in lookup: {len(lookup['files'])}")
    print()

def test_warmup_exercise_coverage():
    """Test that all expected warmup exercises are covered."""
    print("🔥 TESTING WARMUP EXERCISE COVERAGE")
    print("=" * 50)
    
    anatomy = Anatomy()
    
    # Test cases for different contexts
    test_cases = [
        ("PUSH", Context.HOME, ["Shadow Boxing", "Shoulder Dislocates", "Wrist Rocks", "Explosive Jumps/Claps"]),
        ("PUSH", Context.PARK, ["Shadow Boxing", "Shoulder Dislocates", "Wrist Rocks", "Explosive Jumps/Claps"]),
        ("PUSH", Context.GYM, ["Rowing Machine / Jump Rope", "Shoulder Dislocates", "Wrist Rocks", "Explosive Jumps/Claps"]),
        ("LEGS", Context.HOME, ["Shadow Boxing", "Hip 90/90 Switches", "Explosive Jumps/Claps"]),
        ("PULL", Context.HOME, ["Shadow Boxing", "Floor Angels", "Explosive Jumps/Claps"])
    ]
    
    cache_dir = "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache/warmup_cooldown"
    
    for focus, context, expected_exercises in test_cases:
        print(f"📍 {focus} - {context.value}:")
        
        warmup = anatomy.get_warmup(focus, context)
        actual_exercises = [ex['name'] for ex in warmup]
        
        print(f"   Expected: {expected_exercises}")
        print(f"   Actual:   {actual_exercises}")
        
        # Check if all expected exercises are in actual
        missing = set(expected_exercises) - set(actual_exercises)
        extra = set(actual_exercises) - set(expected_exercises)
        
        if not missing and not extra:
            print("   ✅ Perfect match!")
        else:
            if missing:
                print(f"   ❌ Missing: {missing}")
            if extra:
                print(f"   ⚠️  Extra: {extra}")
        
        # Check cache coverage
        cached_exercises = []
        for ex_name in actual_exercises:
            perform_file = f"warmup_perform_{ex_name.lower().replace('/', '_').replace(' ', '_').replace('-', '_').replace('(', '').replace(')', '').replace(',', '').replace('.', '')}.wav"
            filepath = os.path.join(cache_dir, perform_file)
            if os.path.exists(filepath) and os.path.getsize(filepath) > 1000:
                cached_exercises.append(ex_name)
        
        print(f"   💾 Cached: {len(cached_exercises)}/{len(actual_exercises)} exercises")
        print()

def test_static_cache_messages():
    """Test that static pause messages are cached."""
    print("⏸️ TESTING STATIC CACHE MESSAGES")
    print("=" * 50)
    
    static_cache_dir = "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache/static"
    
    static_messages = [
        "workout_paused.wav",
        "resuming.wav",
        "warmup_complete.wav",
        "workout_complete.wav"
    ]
    
    print("📝 Checking static message cache:")
    for filename in static_messages:
        filepath = os.path.join(static_cache_dir, filename)
        if os.path.exists(filepath) and os.path.getsize(filepath) > 1000:
            size_kb = os.path.getsize(filepath) // 1024
            print(f"   ✅ {filename} ({size_kb} KB)")
        else:
            print(f"   ❌ {filename} - MISSING OR EMPTY")
    
    print()

def test_cache_statistics():
    """Display overall cache statistics."""
    print("📊 CACHE STATISTICS")
    print("=" * 50)
    
    cache_dirs = [
        "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache/static",
        "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache/warmup_cooldown", 
        "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache/comprehensive"
    ]
    
    total_files = 0
    total_size = 0
    
    for cache_dir in cache_dirs:
        if os.path.exists(cache_dir):
            files = [f for f in os.listdir(cache_dir) if f.endswith('.wav')]
            dir_size = sum(os.path.getsize(os.path.join(cache_dir, f)) for f in files)
            
            print(f"📁 {os.path.basename(cache_dir)}: {len(files)} files, {dir_size // 1024} KB")
            total_files += len(files)
            total_size += dir_size
    
    print(f"📈 TOTAL: {total_files} files, {total_size // 1024} KB")
    print()

def main():
    print("🧪 VOICE CACHE FIXES VERIFICATION (LIGHTWEIGHT)")
    print("=" * 70)
    print("Testing fixes for:")
    print("1. Shadow Boxing missing from warmup cache")
    print("2. Pause functionality cache availability") 
    print("3. Overall cache coverage")
    print()
    
    test_shadow_boxing_cache_files()
    test_warmup_cooldown_lookup()
    test_warmup_exercise_coverage()
    test_static_cache_messages()
    test_cache_statistics()
    
    print("✅ VOICE CACHE FIXES VERIFICATION COMPLETE")
    print("=" * 70)
    print()
    print("🎯 SUMMARY:")
    print("• Shadow Boxing should now be cached for HOME/PARK contexts")
    print("• Pause messages should be available in static cache")
    print("• Warmup/cooldown coverage should be comprehensive")
    print("• Pattern matching should be more precise")

if __name__ == "__main__":
    main()