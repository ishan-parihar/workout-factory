import sys
import os
from unittest.mock import MagicMock

# Add project root to path
sys.path.append(os.getcwd())

from workout_factory.core.engine import WorkoutEngine
from workout_factory.modules.context import Context
from workout_factory.modules.bio_diagnostics import BioDiagnostician

def verify_phase7():
    print("--- Verifying Phase 7: Evergreen DB & Bio-Diagnosis ---")
    
    # 1. Verify Bio-Diagnostics
    print("\n1. Testing Bio-Diagnostics...")
    diagnostician = BioDiagnostician()
    
    # Case A: Bad Sleep
    res = diagnostician.analyze({"sleep_quality": 4, "stress_level": 5})
    if any("NSDR" in p for p in res):
        print("PASS: Low sleep triggered NSDR protocol.")
    else:
        print(f"FAIL: Low sleep did not trigger NSDR. Got: {res}")
        
    # Case B: High Stress
    res = diagnostician.analyze({"sleep_quality": 7, "stress_level": 9})
    if any("Cortisol" in p for p in res):
        print("PASS: High stress triggered Cortisol protocol.")
    else:
        print(f"FAIL: High stress did not trigger Cortisol protocol. Got: {res}")

    # 2. Verify Calibration Logic
    print("\n2. Testing Calibration Logic...")
    mock_db = MagicMock()
    engine = WorkoutEngine(mock_db)
    
    # Mock History: Cycle is PUSH -> PULL -> LEGS -> CORE. 
    # We want next to be PUSH, so last was CORE.
    # We also need a previous PUSH to calibrate against.
    mock_db.get_history.return_value = [
        {"date": "2023-01-01", "focus": "PUSH", "rpe": 5, "config": {"rounds": 3, "work": 30}},
        {"date": "2023-01-02", "focus": "PULL_NO_BAR", "rpe": 8},
        {"date": "2023-01-03", "focus": "LEGS", "rpe": 8},
        {"date": "2023-01-04", "focus": "CORE_AND_CARDIO", "rpe": 8}
    ]
    
    bio_data = {"soreness": []}
    readiness = 9 # High readiness
    
    plan = engine.generate_routine(bio_data, readiness, Context.GYM)
    
    print(f"Generated Focus: {plan['focus']}") # Should be PUSH
    
    if "Volume Increase" in plan['calibration']:
        print(f"PASS: Low RPE triggered Volume Increase. Mode: {plan['calibration']}")
        print(f"New Config: {plan['config']}")
    else:
        print(f"FAIL: Low RPE did not trigger Volume Increase. Mode: {plan['calibration']}")

    # Mock History: Last PUSH workout was too hard (RPE 10)
    mock_db.get_history.return_value = [
        {"date": "2023-01-01", "focus": "PUSH", "rpe": 10, "config": {"rounds": 3, "work": 30}},
        {"date": "2023-01-02", "focus": "PULL_NO_BAR", "rpe": 8},
        {"date": "2023-01-03", "focus": "LEGS", "rpe": 8},
        {"date": "2023-01-04", "focus": "CORE_AND_CARDIO", "rpe": 8}
    ]
    
    plan = engine.generate_routine(bio_data, readiness, Context.GYM)
    
    if "Deload" in plan['calibration']:
        print(f"PASS: High RPE triggered Deload. Mode: {plan['calibration']}")
        print(f"New Config: {plan['config']}")
    else:
        print(f"FAIL: High RPE did not trigger Deload. Mode: {plan['calibration']}")

    # 3. Verify Anatomy Expansion
    print("\n3. Testing Anatomy Expansion...")
    exercises = engine.anatomy.EXERCISE_DB
    print(f"Total Exercises: {len(exercises)}")
    
    has_hypertrophy = all("hypertrophy_driver" in ex for ex in exercises)
    if has_hypertrophy:
        print("PASS: All exercises have 'hypertrophy_driver' tag.")
    else:
        print("FAIL: Some exercises missing 'hypertrophy_driver' tag.")
        
    has_skill = all("skill_level" in ex for ex in exercises)
    if has_skill:
        print("PASS: All exercises have 'skill_level' tag.")
    else:
        print("FAIL: Some exercises missing 'skill_level' tag.")

    # Check for specific new moves
    names = [ex['name'] for ex in exercises]
    if "Front Lever Tucks" in names and "Sprawl-to-Brawl" in names and "Face Pulls" in names:
        print("PASS: Found new exercises (Front Lever, MMA, Gym Isolation).")
    else:
        print("FAIL: Missing some new exercises.")

if __name__ == "__main__":
    verify_phase7()
