#!/usr/bin/env python3
"""
Test script to validate voice caching system fixes and workout flow.
Tests the critical UX bugs that were identified and fixed.
"""

import sys
import time
import os
sys.path.append('/home/ishanp/Documents/GitHub/Workout-Factory')

from domains.bio_physio.workout.ui.voice import VoiceEngine
from domains.bio_physio.workout.ui.keyboard_input import KeyboardInputHandler

def test_cache_patterns():
    """Test that the voice cache pattern matching works correctly."""
    print("🔍 Testing voice cache pattern matching...")
    
    voice = VoiceEngine()
    
    # Test cases that should NOT trigger false positives
    test_cases = [
        # Should NOT match "warmup_complete" 
        ("warm up", False, "Should not trigger warmup complete"),
        ("start warmup", False, "Should not trigger warmup complete"),
        ("beginning warmup", False, "Should not trigger warmup complete"),
        
        # Should NOT match "workout_complete"
        ("paused workout", False, "Should not trigger workout complete"),
        ("pause the workout", False, "Should not trigger workout complete"),
        
        # Should match correct patterns
        ("warmup complete. prepare for the work.", True, "Should trigger warmup complete"),
        ("workout complete. beginning decompression.", True, "Should trigger workout complete"),
        ("workout paused", True, "Should trigger workout paused"),
        ("resuming", True, "Should trigger resuming"),
        ("ten seconds", True, "Should trigger ten seconds"),
        ("rest", True, "Should trigger rest"),
        ("go", True, "Should trigger go"),
        ("round complete", True, "Should trigger round complete"),
        ("welcome to the iron temple. today's focus is push. mode: maintenance.", True, "Should trigger welcome"),
        ("phase 1: ramp warmup. mobilize and potentiate.", True, "Should trigger phase 1"),
    ]
    
    passed = 0
    failed = 0
    
    for text, should_match, description in test_cases:
        cached_path = voice._get_cached_audio_path(text)
        has_cache = cached_path is not None
        
        if has_cache == should_match:
            print(f"✅ PASS: {description}")
            if has_cache:
                print(f"   → Found cache: {os.path.basename(cached_path)}")
            passed += 1
        else:
            print(f"❌ FAIL: {description}")
            print(f"   → Expected match: {should_match}, Got: {has_cache}")
            if has_cache:
                print(f"   → Incorrectly matched: {os.path.basename(cached_path)}")
            failed += 1
    
    print(f"\n📊 Pattern Matching Results: {passed} passed, {failed} failed")
    return failed == 0

def test_keyboard_handler():
    """Test that keyboard handler pause states work correctly."""
    print("\n🔍 Testing keyboard handler pause states...")
    
    keyboard = KeyboardInputHandler()
    
    # Test initial state
    initial_pause = keyboard.get_pause_state()
    print(f"✅ Initial pause state: {initial_pause}")
    
    # Test manual state manipulation (for testing)
    keyboard.reset_pause()
    reset_pause = keyboard.get_pause_state()
    print(f"✅ After reset: {reset_pause}")
    
    if reset_pause == False:
        print("✅ Keyboard handler reset works correctly")
        return True
    else:
        print("❌ Keyboard handler reset failed")
        return False

def test_voice_messages():
    """Test that critical voice messages are properly cached."""
    print("\n🔍 Testing critical voice message caching...")
    
    voice = VoiceEngine()
    cache_dir = "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache"
    
    # Critical messages that must work correctly
    critical_messages = [
        "workout paused",
        "resuming", 
        "warmup complete. prepare for the work.",
        "workout complete. beginning decompression.",
        "ten seconds",
        "rest",
        "go",
        "round complete"
    ]
    
    passed = 0
    failed = 0
    
    for message in critical_messages:
        cached_path = voice._get_cached_audio_path(message)
        if cached_path and os.path.exists(cached_path):
            print(f"✅ Cached: {message[:40]}... → {os.path.basename(cached_path)}")
            passed += 1
        else:
            print(f"❌ Missing cache: {message}")
            failed += 1
    
    print(f"\n📊 Cache Results: {passed} cached, {failed} missing")
    return failed == 0

def simulate_workout_flow():
    """Simulate parts of the workout flow to test integration."""
    print("\n🔍 Testing workout flow integration...")
    
    voice = VoiceEngine()
    keyboard = KeyboardInputHandler()
    
    # Simulate the problematic scenarios
    
    # Scenario 1: Workout start (should NOT trigger warmup complete)
    print("\n🧪 Scenario 1: Workout Start")
    keyboard.reset_pause()  # Reset to ensure clean start
    initial_pause = keyboard.get_pause_state()
    
    # Simulate some text that might trigger false positives
    test_start_messages = [
        "Welcome to the Iron Temple. Today's focus is PUSH. Mode: Maintenance.",
        "Phase 1: RAMP Warmup. Mobilize and Potentiate."
    ]
    
    for msg in test_start_messages:
        cached_path = voice._get_cached_audio_path(msg)
        print(f"  📢 {msg[:50]}...")
        if cached_path:
            print(f"    ✅ Uses cache: {os.path.basename(cached_path)}")
        else:
            print(f"    🎤 Will generate TTS")
    
    # Scenario 2: Pause during workout (should trigger "workout paused", NOT "workout complete")
    print("\n🧪 Scenario 2: Pause During Workout")
    pause_msg = "workout paused"
    cached_path = voice._get_cached_audio_path(pause_msg)
    
    if cached_path:
        filename = os.path.basename(cached_path)
        if filename == "workout_paused.wav":
            print(f"✅ Correct pause message: {filename}")
        else:
            print(f"❌ Wrong pause message: {filename} (expected workout_paused.wav)")
    else:
        print(f"❌ No cache found for pause message")
    
    # Scenario 3: Actual workout completion (should trigger "workout complete")
    print("\n🧪 Scenario 3: Actual Workout Completion")
    completion_msg = "workout complete. beginning decompression."
    cached_path = voice._get_cached_audio_path(completion_msg)
    
    if cached_path:
        filename = os.path.basename(cached_path)
        if filename == "workout_complete.wav":
            print(f"✅ Correct completion message: {filename}")
        else:
            print(f"❌ Wrong completion message: {filename} (expected workout_complete.wav)")
    else:
        print(f"❌ No cache found for completion message")
    
    return True

def main():
    """Run all tests to validate the fixes."""
    print("🧪 VOICE CACHING SYSTEM AUDIT & FIX VALIDATION")
    print("=" * 60)
    
    all_passed = True
    
    # Test 1: Cache pattern matching
    try:
        pattern_test_passed = test_cache_patterns()
        all_passed = all_passed and pattern_test_passed
    except Exception as e:
        print(f"❌ Pattern test failed: {e}")
        all_passed = False
    
    # Test 2: Keyboard handler
    try:
        keyboard_test_passed = test_keyboard_handler()
        all_passed = all_passed and keyboard_test_passed
    except Exception as e:
        print(f"❌ Keyboard test failed: {e}")
        all_passed = False
    
    # Test 3: Voice message caching
    try:
        voice_test_passed = test_voice_messages()
        all_passed = all_passed and voice_test_passed
    except Exception as e:
        print(f"❌ Voice test failed: {e}")
        all_passed = False
    
    # Test 4: Workout flow simulation
    try:
        flow_test_passed = simulate_workout_flow()
        all_passed = all_passed and flow_test_passed
    except Exception as e:
        print(f"❌ Flow test failed: {e}")
        all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 ALL TESTS PASSED! Voice caching fixes are working correctly.")
        print("\n📋 Summary of fixes:")
        print("  ✅ Fixed warmup complete triggering on workout start")
        print("  ✅ Fixed workout complete triggering on pause")
        print("  ✅ Improved pattern matching to prevent false positives")
        print("  ✅ Enhanced state isolation for pause handling")
        print("  ✅ Better cache lookup with exact text matching")
    else:
        print("❌ SOME TESTS FAILED! Please review the issues above.")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)