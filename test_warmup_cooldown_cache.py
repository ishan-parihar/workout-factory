#!/usr/bin/env python3
"""
Test for Warm-up and Cool-down Exercise Cache
Verifies that the critical warm-up and cool-down exercises are properly cached.
"""

import sys
import os
sys.path.append('/home/ishanp/Documents/GitHub/Workout-Factory')

def test_warmup_cooldown_cache():
    """Test that warm-up and cool-down exercises are cached."""
    print("🔥 TESTING WARM-UP & COOL-DOWN EXERCISE CACHE")
    print("=" * 55)
    
    try:
        from domains.bio_physio.workout.modules.anatomy import Anatomy
        from domains.bio_physio.workout.modules.context import Context
        from domains.bio_physio.workout.ui.voice import VoiceEngine
        
        anatomy = Anatomy()
        voice = VoiceEngine()
        
        # Get all warm-up exercises
        print("🔥 WARM-UP EXERCISE TESTING:")
        print("-" * 35)
        
        warmup_exercises = []
        for focus in ['PUSH', 'PULL', 'LEGS', 'CORE_AND_CARDIO']:
            warmup = anatomy.get_warmup(focus, Context.GYM)
            for ex in warmup:
                warmup_exercises.append((focus, ex['name'], ex['why']))
        
        # Test warm-up exercise caching
        warmup_covered = 0
        for focus, name, why in warmup_exercises:
            # Test the exact messages that main.py speaks
            perform_msg = f"Perform {name}."
            explain_msg = f"{name}: {why}"
            
            # Test perform message
            cached_path = voice._get_cached_audio_path(perform_msg)
            if cached_path:
                warmup_covered += 1
                print(f"✅ {focus}: {name}")
                print(f"   📢 \"{perform_msg}\" → {os.path.basename(cached_path)}")
            else:
                print(f"❌ {focus}: {name}")
                print(f"   📢 \"{perform_msg}\" → NO CACHE (will use TTS)")
        
        print(f"\n📊 WARM-UP COVERAGE: {warmup_covered}/{len(warmup_exercises)} ({warmup_covered/len(warmup_exercises)*100:.1f}%)")
        
        # Get all cool-down exercises
        print("\n❄️ COOL-DOWN EXERCISE TESTING:")
        print("-" * 35)
        
        cooldown_exercises = []
        for focus in ['PUSH', 'PULL', 'LEGS', 'CORE_AND_CARDIO']:
            cooldown = anatomy.get_cooldown(focus)
            for ex in cooldown:
                cooldown_exercises.append((focus, ex['name'], ex['why']))
        
        # Test cool-down exercise caching
        cooldown_covered = 0
        for focus, name, why in cooldown_exercises:
            # Test the exact messages that main.py speaks
            transition_msg = f"Transition to {name}."
            explain_msg = f"{name}: {why}"
            
            # Test transition message
            cached_path = voice._get_cached_audio_path(transition_msg)
            if cached_path:
                cooldown_covered += 1
                print(f"✅ {focus}: {name}")
                print(f"   📢 \"{transition_msg}\" → {os.path.basename(cached_path)}")
            else:
                print(f"❌ {focus}: {name}")
                print(f"   📢 \"{transition_msg}\" → NO CACHE (will use TTS)")
        
        print(f"\n📊 COOL-DOWN COVERAGE: {cooldown_covered}/{len(cooldown_exercises)} ({cooldown_covered/len(cooldown_exercises)*100:.1f}%)")
        
        # Overall assessment
        total_exercises = len(warmup_exercises) + len(cooldown_exercises)
        total_covered = warmup_covered + cooldown_covered
        overall_coverage = total_covered / total_exercises * 100 if total_exercises > 0 else 0
        
        print(f"\n🏆 OVERALL WARM-UP/COOL-DOWN COVERAGE: {total_covered}/{total_exercises} ({overall_coverage:.1f}%)")
        
        return overall_coverage, total_covered, total_exercises
        
    except Exception as e:
        print(f"❌ Warm-up/cool-down cache test failed: {e}")
        return 0, 0, 0

def check_cache_files():
    """Check what warm-up/cool-down cache files exist."""
    print("\n📁 WARM-UP/COOL-DOWN CACHE FILE ANALYSIS:")
    print("=" * 50)
    
    cache_dir = "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache/warmup_cooldown"
    
    if not os.path.exists(cache_dir):
        print("❌ Warm-up/cool-down cache directory doesn't exist yet")
        return {}
    
    files = [f for f in os.listdir(cache_dir) if f.endswith('.wav')]
    print(f"📊 Total cache files: {len(files)}")
    
    # Categorize files
    warmup_files = [f for f in files if f.startswith('warmup_')]
    cooldown_files = [f for f in files if f.startswith('cooldown_')]
    
    print(f"🔥 Warm-up files: {len(warmup_files)}")
    print(f"❄️ Cool-down files: {len(cooldown_files)}")
    
    # Show examples
    if warmup_files:
        print(f"\n🔥 WARM-UP CACHE EXAMPLES:")
        for f in warmup_files[:3]:
            size = os.path.getsize(f"{cache_dir}/{f}")
            print(f"   • {f} ({size} bytes)")
        if len(warmup_files) > 3:
            print(f"   ... and {len(warmup_files) - 3} more")
    
    if cooldown_files:
        print(f"\n❄️ COOL-DOWN CACHE EXAMPLES:")
        for f in cooldown_files[:3]:
            size = os.path.getsize(f"{cache_dir}/{f}")
            print(f"   • {f} ({size} bytes)")
        if len(cooldown_files) > 3:
            print(f"   ... and {len(cooldown_files) - 3} more")
    
    return {
        'total': len(files),
        'warmup': len(warmup_files),
        'cooldown': len(cooldown_files),
        'all_files': files
    }

def simulate_workout_phases():
    """Simulate the actual workout phases to test the integration."""
    print("\n🎯 SIMULATING WORKOUT PHASES:")
    print("=" * 40)
    
    try:
        from domains.bio_physio.workout.modules.anatomy import Anatomy
        from domains.bio_physio.workout.modules.context import Context
        from domains.bio_physio.workout.ui.voice import VoiceEngine
        
        anatomy = Anatomy()
        voice = VoiceEngine()
        
        # Simulate PUSH workout warm-up
        print("🔥 PUSH WORKOUT WARM-UP SIMULATION:")
        warmup = anatomy.get_warmup('PUSH', Context.GYM)
        
        for ex in warmup[:2]:  # Test first 2 exercises
            print(f"   📢 Testing: {ex['name']}")
            
            # These are the exact messages main.py would speak
            messages = [
                f"Perform {ex['name']}",
                f"{ex['name']}: {ex['why']}"
            ]
            
            for msg in messages:
                cached_path = voice._get_cached_audio_path(msg)
                status = "✅ CACHED" if cached_path else "❌ TTS"
                print(f"      \"{msg}\" → {status}")
        
        # Simulate PUSH workout cool-down
        print("\n❄️ PUSH WORKOUT COOL-DOWN SIMULATION:")
        cooldown = anatomy.get_cooldown('PUSH')
        
        for ex in cooldown:
            print(f"   📢 Testing: {ex['name']}")
            
            # These are the exact messages main.py would speak
            messages = [
                f"Transition to {ex['name']}",
                f"{ex['name']}: {ex['why']}"
            ]
            
            for msg in messages:
                cached_path = voice._get_cached_audio_path(msg)
                status = "✅ CACHED" if cached_path else "❌ TTS"
                print(f"      \"{msg}\" → {status}")
        
    except Exception as e:
        print(f"❌ Phase simulation failed: {e}")

def main():
    """Run comprehensive warm-up/cool-down cache testing."""
    print("🚨 WARM-UP & COOL-DOWN CACHE VERIFICATION")
    print("🎯 Ensuring complete coverage for workout phases")
    print("=" * 60)
    
    # Check cache files
    cache_info = check_cache_files()
    
    # Test cache coverage
    coverage_percent, covered, total = test_warmup_cooldown_cache()
    
    # Simulate workout phases
    simulate_workout_phases()
    
    print("\n" + "=" * 60)
    print("🏆 WARM-UP/COOL-DOWN CACHE VERIFICATION COMPLETE")
    
    if coverage_percent >= 90:
        print("🎉 EXCELLENT! Warm-up/cool-down exercises fully cached!")
        print("✅ Users will hear instant trainer guidance during warm-up/cool-down")
        print("⚡ No delays during critical transition phases")
    elif coverage_percent >= 70:
        print("👍 GOOD! Most warm-up/cool-down exercises cached")
        print("⚠️ Some exercises may use TTS but core experience is solid")
    elif coverage_percent >= 40:
        print("⚠️ MODERATE coverage - many warm-up/cool-down exercises need caching")
        print("🔧 Cache generation may still be in progress")
    else:
        print("❌ LIMITED coverage - extensive TTS usage expected for warm-up/cool-down")
        print("🚨 This is a critical gap affecting user experience")
    
    print(f"\n📈 Current coverage: {coverage_percent:.1f}%")
    print(f"📁 Cache files generated: {cache_info.get('total', 0)}")
    
    # Check if generation is still running
    try:
        import subprocess
        result = subprocess.run(['pgrep', '-f', 'fix_warmup_cooldown_cache.py'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("🔄 Cache generation still running in background...")
    except:
        pass
    
    return coverage_percent >= 70

if __name__ == "__main__":
    success = main()