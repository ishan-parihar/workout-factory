from domains.bio_physio.workout.modules.anatomy import Anatomy
from domains.bio_physio.workout.modules.nutrition import Nutritionist
# from workout_factory.core.config import DEFAULT_ROUNDS, DEFAULT_WORK_TIME, DEFAULT_REST_TIME # TODO: Move these constants
from domains.bio_physio.workout.internal.calibration import CalibrationEngine # Assuming calibration is also in internal
from domains.bio_physio.workout.modules.bio_diagnostics import BioDiagnostician

# Temporary Constants until moved to Config
DEFAULT_ROUNDS = 3
DEFAULT_WORK_TIME = 45
DEFAULT_REST_TIME = 60

class WorkoutEngine:
    def __init__(self, db):
        self.anatomy = Anatomy()
        self.nutritionist = Nutritionist()
        self.db = db
        self.calibrator = CalibrationEngine()
        self.diagnostician = BioDiagnostician()

    def generate_routine(self, bio_data, readiness, context):
        # 1. Determine Split (PPL Rotation)
        history = self.db.get_history()
        
        # Rotation: PUSH -> PULL_NO_BAR -> LEGS -> CORE_AND_CARDIO
        # Note: PULL_NO_BAR is just a label, we map it to PULL in anatomy
        rotation = ["PUSH", "PULL_NO_BAR", "LEGS", "CORE_AND_CARDIO"]
        
        # Temporal Safety Check
        last_timestamp = history[-1]['date'] if history else None
        is_safe, safety_adjustment = self.calibrator.check_temporal_safety(last_timestamp)

        if not history:
            focus = "PUSH"
        else:
            last_focus = history[-1]['focus']
            try:
                idx = rotation.index(last_focus)
                focus = rotation[(idx + 1) % len(rotation)]
            except ValueError:
                focus = "PUSH"

        # Soreness Skip Logic
        sore_muscles = bio_data.get('soreness', []) # List of strings
        
        # Map soreness to workout types to skip
        skip_map = {
            "Chest/Triceps": "PUSH",
            "Back/Biceps": "PULL_NO_BAR",
            "Legs": "LEGS",
            "Core": "CORE_AND_CARDIO"
        }
        
        # Identify blocked workouts based on soreness
        blocked_workouts = []
        if "Full Body" in sore_muscles:
             blocked_workouts = rotation # All blocked
        else:
             for muscle in sore_muscles:
                 if muscle in skip_map:
                     blocked_workouts.append(skip_map[muscle])

        # If current focus is blocked, rotate until we find a free one
        attempts = 0
        while focus in blocked_workouts and attempts < 4:
            try:
                idx = rotation.index(focus)
                focus = rotation[(idx + 1) % len(rotation)]
                attempts += 1
            except ValueError:
                break
        
        # If everything is blocked (e.g. Full Body sore), default to Active Recovery
        if attempts >= 4:
             focus = "CORE_AND_CARDIO"
             readiness = min(readiness, 3) # Force recovery mode
            
        # If we skipped due to soreness, lower intensity slightly
        if attempts > 0:
            readiness = min(readiness, 7)

        # 2. Autoregulation (Intensity)
        if readiness < 4:
            intensity = "Recovery"
            config = {"rounds": 2, "work": 30, "rest": 90}
        elif readiness < 8:
            intensity = "Maintenance"
            config = {"rounds": DEFAULT_ROUNDS, "work": DEFAULT_WORK_TIME, "rest": DEFAULT_REST_TIME}
        else:
            intensity = "Progressive Overload"
            config = {"rounds": 4, "work": 45, "rest": 45}

        # Apply Safety Adjustment if needed
        if not is_safe and safety_adjustment:
            intensity = "LIGHT (Double Session)"
            config['rounds'] += safety_adjustment['rounds_adjustment']
            config['rest'] += safety_adjustment['rest_adjustment']

        # 3. Calibration (Progressive Overload based on History)
        # Find last workout of this specific focus
        last_specific = next((entry for entry in reversed(history) if entry['focus'] == focus), None)
        calibration_mode = self.calibrator.calculate_progression(last_specific)
        
        # Real Calibration Logic: Adjust Volume based on RPE
        if last_specific and intensity != "Recovery":
            last_rpe = last_specific.get('rpe', 7)
            
            if last_rpe < 6:
                # Too easy, increase volume
                calibration_mode = "Volume Increase (RPE < 6)"
                config['rounds'] += 1
                config['work'] += 5
            elif last_rpe > 9:
                # Too hard, deload
                calibration_mode = "Deload (RPE > 9)"
                config['rounds'] = max(2, config['rounds'] - 1)
        
        # Only apply progressive overload if we are already in a high readiness state
        if intensity == "Progressive Overload" and "Volume Increase" not in calibration_mode:
             config = self.calibrator.adjust_config(config, calibration_mode)

        # 4. Select Exercises (Context Aware)
        exercises = self.anatomy.get_exercises(focus, context, intensity)
        
        # 5. Select Warmup & Cooldown (Targeted)
        warmup = self.anatomy.get_warmup(focus, context)
        cooldown = self.anatomy.get_cooldown(focus)

        # 6. Nutrition
        tips = self.nutritionist.get_advice(intensity)
        
        # 7. Bio-Diagnostics
        diagnostics = self.diagnostician.analyze(bio_data)

        return {
            "focus": focus,
            "context": context.value,
            "intensity": intensity,
            "config": config,
            "exercises": exercises,
            "warmup": warmup,
            "cooldown": cooldown,
            "tips": tips,
            "diagnostics": diagnostics,
            "note": f"Mode: {intensity} | Calibration: {calibration_mode} | Context: {context.value}",
            "calibration": calibration_mode,
            "safety_warning": safety_adjustment['warning'] if not is_safe and safety_adjustment else None
        }
