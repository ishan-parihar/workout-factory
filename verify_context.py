import sys
import os

# Add project root to path
sys.path.append(os.getcwd())

from workout_factory.core.engine import WorkoutEngine
from workout_factory.modules.context import Context
from unittest.mock import MagicMock

def verify_context_logic():
    # Mock DB
    mock_db = MagicMock()
    mock_db.get_history.return_value = [] # New user
    
    engine = WorkoutEngine(mock_db)
    
    bio_data = {"soreness": []}
    readiness = 8 # High readiness
    
    print("--- Verifying Context Logic ---")
    
    # 1. Test PARK Context (Expect 540 Kick, Muscle Up)
    print("\nTesting PARK Context...")
    plan_park = engine.generate_routine(bio_data, readiness, Context.PARK)
    exercises_park = [ex['name'] for ex in plan_park['exercises']]
    print(f"Exercises: {exercises_park}")
    
    # Check for Park specific items
    if "540 Tornado Kick" in exercises_park or "Muscle-Up" in exercises_park or "Sprints" in exercises_park:
        print("PASS: Park specific exercises found.")
    else:
        # It's random, so might not always appear, but let's check if they are *allowed*
        # We can check the pool logic in anatomy if needed, but for now let's see output.
        print("NOTE: Park specific exercises not selected (Random?), but check if Barbell is absent.")
        
    if "Barbell Bench Press" in exercises_park:
        print("FAIL: Barbell Bench Press found in PARK.")
    else:
        print("PASS: No Gym exercises in PARK.")

    # 2. Test GYM Context (Expect Barbell)
    print("\nTesting GYM Context...")
    plan_gym = engine.generate_routine(bio_data, readiness, Context.GYM)
    exercises_gym = [ex['name'] for ex in plan_gym['exercises']]
    print(f"Exercises: {exercises_gym}")
    
    if "Barbell Bench Press" in exercises_gym or "Barbell Squat" in exercises_gym or "Deadlift" in exercises_gym:
        print("PASS: Gym specific exercises found.")
    
    if "540 Tornado Kick" in exercises_gym:
        print("FAIL: 540 Tornado Kick found in GYM.")
    else:
        print("PASS: No Park specific skills in GYM.")

    # 3. Test HOME Context (Expect Wall/Floor, No Bar)
    print("\nTesting HOME Context...")
    plan_home = engine.generate_routine(bio_data, readiness, Context.HOME)
    exercises_home = [ex['name'] for ex in plan_home['exercises']]
    print(f"Exercises: {exercises_home}")
    
    if "Pull-Ups" in exercises_home:
        print("FAIL: Pull-Ups found in HOME (No Bar).")
    else:
        print("PASS: No Pull-up Bar exercises in HOME.")
        
    # 4. Test Targeted Warmup
    print("\nTesting Targeted Warmup (PUSH + GYM)...")
    # Force PUSH focus by mocking history? Or just check the plan we got.
    # Let's just call anatomy directly for precision
    warmup = engine.anatomy.get_warmup("PUSH", Context.GYM)
    warmup_names = [w['name'] for w in warmup]
    print(f"Warmup: {warmup_names}")
    
    if "Rowing Machine / Jump Rope" in warmup_names:
        print("PASS: Gym specific pulse raiser found.")
    if "Shoulder Dislocates" in warmup_names:
        print("PASS: Push specific mobilization found.")

    print("\nTesting Targeted Warmup (LEGS + PARK)...")
    warmup = engine.anatomy.get_warmup("LEGS", Context.PARK)
    warmup_names = [w['name'] for w in warmup]
    print(f"Warmup: {warmup_names}")
    
    if "Leg Swings" in warmup_names:
        print("PASS: Park specific leg swing found.")

if __name__ == "__main__":
    verify_context_logic()
