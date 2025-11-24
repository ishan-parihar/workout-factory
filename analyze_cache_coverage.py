#!/usr/bin/env python3
"""
Simple Test for Trainer Voice Cache Coverage
Tests cache files without requiring pygame imports.
"""

import os
import sys
import json
sys.path.append('/home/ishanp/Documents/GitHub/Workout-Factory')

def check_cache_files():
    """Check what cache files exist."""
    print("🔍 CHECKING TRAINER VOICE CACHE COVERAGE")
    print("=" * 50)
    
    cache_dir = "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache"
    
    # Check static cache
    static_dir = f"{cache_dir}/static"
    static_files = []
    if os.path.exists(static_dir):
        static_files = [f for f in os.listdir(static_dir) if f.endswith('.wav')]
        print(f"📁 Static cache: {len(static_files)} files")
    
    # Check comprehensive cache
    comprehensive_dir = f"{cache_dir}/comprehensive"
    comprehensive_files = []
    if os.path.exists(comprehensive_dir):
        comprehensive_files = [f for f in os.listdir(comprehensive_dir) if f.endswith('.wav')]
        print(f"📁 Comprehensive cache: {len(comprehensive_files)} files")
    
    # Check lookup files
    lookup_files = []
    for lookup_name in ['voice_lookup.json', 'comprehensive_voice_lookup.json']:
        lookup_path = f"{cache_dir}/{lookup_name}"
        if os.path.exists(lookup_path):
            try:
                with open(lookup_path, 'r') as f:
                    lookup = json.load(f)
                    lookup_files.append({
                        'name': lookup_name,
                        'messages': lookup.get('total_messages', len(lookup.get('files', {}))),
                        'categories': lookup.get('categories', {})
                    })
                    print(f"📋 {lookup_name}: {lookup.get('total_messages', len(lookup.get('files', {})))} messages")
            except Exception as e:
                print(f"❌ Failed to read {lookup_name}: {e}")
    
    # Check exercise cache
    exercises_dir = f"{cache_dir}/exercises"
    exercise_files = []
    if os.path.exists(exercises_dir):
        exercise_files = [f for f in os.listdir(exercises_dir) if f.endswith('.wav')]
        print(f"📁 Exercises cache: {len(exercise_files)} files")
    
    total_files = len(static_files) + len(comprehensive_files) + len(exercise_files)
    print(f"\n🏆 TOTAL CACHE FILES: {total_files}")
    
    return {
        'static': static_files,
        'comprehensive': comprehensive_files,
        'exercises': exercise_files,
        'lookup_files': lookup_files,
        'total': total_files
    }

def analyze_exercise_coverage():
    """Analyze what exercises are covered in the cache."""
    print("\n🎯 ANALYZING EXERCISE COVERAGE")
    print("=" * 40)
    
    try:
        from domains.bio_physio.workout.modules.anatomy import Anatomy
        from domains.bio_physio.workout.modules.context import Context
        
        anatomy = Anatomy()
        
        # Get all exercises
        all_exercises = anatomy.EXERCISE_DB
        print(f"📊 Total exercises in database: {len(all_exercises)}")
        
        # Analyze by category
        categories = {}
        for ex in all_exercises:
            target = ex['target']
            if target not in categories:
                categories[target] = []
            categories[target].append(ex['name'])
        
        print(f"\n📍 Exercise categories:")
        for category, exercises in categories.items():
            print(f"   {category}: {len(exercises)} exercises")
            for ex in exercises[:3]:  # Show first 3
                print(f"      • {ex}")
            if len(exercises) > 3:
                print(f"      • ... and {len(exercises) - 3} more")
        
        return categories
        
    except Exception as e:
        print(f"❌ Exercise analysis failed: {e}")
        return {}

def check_warmup_cooldown():
    """Check warmup and cooldown coverage."""
    print("\n🔥 WARMUP & COOLDOWN ANALYSIS")
    print("=" * 35)
    
    try:
        from domains.bio_physio.workout.modules.anatomy import Anatomy
        from domains.bio_physio.workout.modules.context import Context
        
        anatomy = Anatomy()
        
        # Warmup analysis
        print("🔥 Warmup exercises:")
        all_warmup = []
        for focus in ['PUSH', 'PULL', 'LEGS', 'CORE_AND_CARDIO']:
            warmup = anatomy.get_warmup(focus, Context.GYM)
            print(f"   {focus}: {len(warmup)} exercises")
            for ex in warmup:
                all_warmup.append((focus, ex['name']))
                print(f"      • {ex['name']}")
        
        # Cooldown analysis
        print("\n❄️ Cooldown exercises:")
        all_cooldown = []
        for focus in ['PUSH', 'PULL', 'LEGS', 'CORE_AND_CARDIO']:
            cooldown = anatomy.get_cooldown(focus)
            print(f"   {focus}: {len(cooldown)} exercises")
            for ex in cooldown:
                all_cooldown.append((focus, ex['name']))
                print(f"      • {ex['name']}")
        
        return {
            'warmup': all_warmup,
            'cooldown': all_cooldown,
            'total_warmup': len(all_warmup),
            'total_cooldown': len(all_cooldown)
        }
        
    except Exception as e:
        print(f"❌ Warmup/cooldown analysis failed: {e}")
        return {}

def estimate_cache_coverage():
    """Estimate cache coverage based on files."""
    print("\n📊 CACHE COVERAGE ESTIMATION")
    print("=" * 35)
    
    cache_info = check_cache_files()
    exercise_categories = analyze_exercise_coverage()
    warmup_cooldown = check_warmup_cooldown()
    
    # Calculate estimated coverage
    total_main_exercises = sum(len(exercises) for exercises in exercise_categories.values())
    total_warmup_cooldown = warmup_cooldown.get('total_warmup', 0) + warmup_cooldown.get('total_cooldown', 0)
    
    # Each exercise should have multiple cache files (perform, ready, transition, explain, coach)
    estimated_needed_files = (total_main_exercises + total_warmup_cooldown) * 5  # 5 variations per exercise
    
    comprehensive_files = len(cache_info['comprehensive'])
    static_files = len(cache_info['static'])
    exercise_files = len(cache_info['exercises'])
    
    total_cache_files = comprehensive_files + static_files + exercise_files
    
    coverage_percent = min(100, (total_cache_files / estimated_needed_files) * 100) if estimated_needed_files > 0 else 0
    
    print(f"📊 Estimated coverage: {total_cache_files}/{estimated_needed_files} files ({coverage_percent:.1f}%)")
    print(f"   • Main exercises: {total_main_exercises}")
    print(f"   • Warmup/Cooldown: {total_warmup_cooldown}")
    print(f"   • Cache files generated: {total_cache_files}")
    
    return {
        'coverage_percent': coverage_percent,
        'total_cache_files': total_cache_files,
        'estimated_needed': estimated_needed_files
    }

def main():
    """Run comprehensive cache analysis."""
    print("🏋️ TRAINER VOICE CACHE ANALYSIS")
    print("🎯 Assessing completeness of trainer experience")
    print("=" * 55)
    
    coverage_info = estimate_cache_coverage()
    
    print("\n" + "=" * 55)
    print("🏆 ANALYSIS COMPLETE")
    
    coverage_percent = coverage_info['coverage_percent']
    
    if coverage_percent >= 90:
        print("🎉 EXCELLENT! Comprehensive trainer cache nearly complete!")
        print("✅ Users will experience professional trainer guidance")
        print("⚡ Ultra-low latency for authentic interaction")
    elif coverage_percent >= 70:
        print("👍 GOOD! Strong trainer cache coverage")
        print("⚠️ Some exercises may use TTS but core experience is solid")
    elif coverage_percent >= 50:
        print("⚠️ MODERATE coverage - many exercises need caching")
        print("🔧 Consider completing comprehensive cache generation")
    else:
        print("❌ LIMITED coverage - extensive TTS usage expected")
        print("🚨 Recommend running comprehensive cache generation")
    
    print(f"\n📈 Current coverage: {coverage_percent:.1f}%")
    print(f"📁 Total cache files: {coverage_info['total_cache_files']}")
    
    # Check if comprehensive cache is still generating
    comprehensive_dir = "/home/ishanp/Documents/GitHub/Workout-Factory/voice_cache/comprehensive"
    if os.path.exists(comprehensive_dir):
        files = [f for f in os.listdir(comprehensive_dir) if f.endswith('.wav')]
        print(f"🔄 Comprehensive cache generation in progress: {len(files)} files generated")
        if len(files) > 0:
            print("   ⏳ Background generation still running...")
    
    return coverage_percent >= 70

if __name__ == "__main__":
    success = main()