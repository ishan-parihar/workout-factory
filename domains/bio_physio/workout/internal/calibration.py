from datetime import datetime, timedelta

class CalibrationEngine:
    def __init__(self):
        pass

    def check_temporal_safety(self, last_timestamp_str):
        """
        Checks if the user is working out too soon (Double Session).
        Returns (is_safe, adjustment_dict).
        """
        if not last_timestamp_str:
            return True, None

        try:
            last_time = datetime.fromisoformat(last_timestamp_str)
            current_time = datetime.now()
            hours_since = (current_time - last_time).total_seconds() / 3600

            if hours_since < 8:
                return False, {
                    "intensity": "LIGHT",
                    "rounds_adjustment": -1,
                    "rest_adjustment": 30,
                    "warning": f"Double Session Detected ({hours_since:.1f}h since last). Intensity Reduced."
                }
            return True, None
        except ValueError:
            return True, None

    def calculate_progression(self, last_workout):
        """
        Determines the progression strategy based on the last workout of the same type.
        Returns "INCREASE", "MAINTAIN", or "DELOAD".
        """
        if not last_workout:
            return "MAINTAIN"

        rpe = last_workout.get('rpe', 0)
        
        if rpe < 6:
            return "INCREASE"
        elif rpe > 9:
            return "DELOAD"
        else:
            return "MAINTAIN"

    def adjust_config(self, config, calibration_mode):
        """
        Modifies the workout configuration based on the calibration mode.
        """
        new_config = config.copy()
        
        if calibration_mode == "INCREASE":
            # Add 5s work time OR 1 set (we'll prioritize work time for now)
            new_config['work'] += 5
            new_config['note'] = "Progressive Overload: Work time increased by 5s."
        elif calibration_mode == "DELOAD":
            new_config['work'] = max(20, new_config['work'] - 5)
            new_config['note'] = "Deload: Work time reduced by 5s."
        else:
            new_config['note'] = "Maintenance: Sweet spot volume."
            
        return new_config
