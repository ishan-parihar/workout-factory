class BioDiagnostician:
    def __init__(self):
        pass

    def analyze(self, bio_data):
        """
        Analyzes bio-data and returns a list of recommended protocols.
        
        bio_data structure expected:
        {
            "sleep_quality": int (1-10),
            "stress_level": int (1-10),
            "soreness": list of strings,
            "hydration": int (1-10)
        }
        """
        protocols = []
        
        sleep = bio_data.get('sleep_quality', 5)
        stress = bio_data.get('stress_level', 5)
        soreness = bio_data.get('soreness', [])
        hydration = bio_data.get('hydration', 5)

        # 1. Sleep Analysis
        if sleep <= 4:
            protocols.append("PROTOCOL: NSDR (Non-Sleep Deep Rest) required immediately post-workout.")
        elif sleep <= 6:
            protocols.append("PROTOCOL: Ingest 500mg Magnesium Bisglycinate tonight.")

        # 2. Stress Analysis
        if stress >= 8:
            protocols.append("PROTOCOL: Cortisol High. Avoid high-intensity intervals; keep Heart Rate < 140bpm.")
            protocols.append("PROTOCOL: Box Breathing (4-4-4-4) for 5 mins pre-bed.")
        elif stress >= 6:
            protocols.append("PROTOCOL: 10 mins Nature Walk / Sunlight exposure recommended.")

        # 3. Soreness/Recovery Analysis
        if "Full Body" in soreness or len(soreness) > 2:
            protocols.append("PROTOCOL: Systemic Fatigue. Increase protein intake by 20g today.")
            protocols.append("PROTOCOL: Contrast Showers (Hot/Cold) tonight.")

        # 4. Hydration Analysis
        if hydration <= 4:
             protocols.append("PROTOCOL: Electrolyte loading required. Add pinch of salt to water.")

        return protocols
