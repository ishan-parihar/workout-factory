import random

class Anatomy:
    def __init__(self):
        # Tagging System: Target, Mechanism, Equipment_Req
        self.library = {
            "PUSH": {
                "COMPOUND": [
                    {"name": "Explosive Push-Ups", "why": "Targets Fast-Twitch Type II fibers. Mimics punching power.", "tags": ["Chest", "Explosive", "None"], "guide": "Explode up so hands leave ground. Land soft."},
                    {"name": "Pike Push-Ups", "why": "Vertical pressing chain. Essential for Handstand progression.", "tags": ["Shoulders", "Vertical Push", "None"], "guide": "Hips high, V-shape. Head touches ground ahead of hands."},
                    {"name": "Archer Push-Ups", "why": "Unilateral load. High mechanical tension for hypertrophy.", "tags": ["Chest", "Unilateral", "None"], "guide": "One arm straight, one arm bends. Shift weight to bent arm."},
                    {"name": "Spiderman Push-Ups", "why": "Integrates obliques and hip mobility with pressing.", "tags": ["Chest", "Mobility", "None"], "guide": "Bring knee to elbow as you lower down."},
                    {"name": "Deficit Push-Ups", "why": "Increases ROM for stretch-mediated hypertrophy.", "tags": ["Chest", "Hypertrophy", "Books/Blocks"], "guide": "Hands elevated on books. Chest touches floor. Deep stretch."}
                ],
                "ISOLATION": [
                    {"name": "Tricep Bows (Tiger Bends)", "why": "Isolates the long head of the tricep.", "tags": ["Triceps", "Isolation", "None"], "guide": "Forearms on ground. Push up using only triceps."},
                    {"name": "Planche Leans", "why": "Straight arm scapular strength (Serratus Anterior).", "tags": ["Shoulders", "Static", "None"], "guide": "Lean forward with straight arms. Round upper back."}
                ]
            },
            "PULL_NO_BAR": {
                "COMPOUND": [
                    {"name": "Floor Sliders / Pulls", "why": "Lying prone, pull body forward using lats against floor friction.", "tags": ["Lats", "Horizontal Pull", "Floor"], "guide": "Slide on floor. Pull body forward with hands."},
                    {"name": "Reverse Snow Angels", "why": "Time under tension for Rhomboids and Rear Delts.", "tags": ["Upper Back", "Time Under Tension", "None"], "guide": "Face down. Arms sweep from hips to overhead. Don't touch floor."},
                    {"name": "Prone Cobras", "why": "Strengthens erector spinae to counter-act 'Boxer's Slouch'.", "tags": ["Lower Back", "Posture", "None"], "guide": "Lift chest and legs. Squeeze shoulder blades. Hold."}
                ],
                "ISOLATION": [
                    {"name": "Towel Bicep Isometric", "why": "Step on towel, pull up. Max effort isometric holds.", "tags": ["Biceps", "Isometric", "Towel"], "guide": "Stand on towel. Pull ends up hard. Hold 10s."},
                    {"name": "Rear Delt T-Raises", "why": "Lying prone. Thumbs up. Hits the rotator cuff.", "tags": ["Rear Delts", "Isolation", "None"], "guide": "Face down. Arms out to side. Thumbs up. Lift."}
                ]
            },
            "LEGS": {
                "COMPOUND": [
                    {"name": "Bulgarian Split Squat", "why": "The King of legs. Fixes imbalances. High glute recruitment.", "tags": ["Quads", "Glutes", "Unilateral", "Bench/Chair"], "guide": "Rear foot elevated. Deep lunge. Keep torso upright."},
                    {"name": "Shrimp Squat", "why": "Quads/Patellar tendon resilience.", "tags": ["Quads", "Balance", "None"], "guide": "Hold one foot behind. Squat on other leg. Knee touches floor."},
                    {"name": "Lunges (Jump switch)", "why": "Explosive power endurance.", "tags": ["Legs", "Explosive", "None"], "guide": "Lunge, jump, switch legs in air. Land soft."}
                ],
                "ISOLATION": [
                    {"name": "Nordic Hamstring Negatives", "why": "Bulletproofs hamstrings. Essential for high kicks.", "tags": ["Hamstrings", "Eccentric", "Anchor"], "guide": "Anchor feet. Lower torso slowly. Catch with hands."},
                    {"name": "Single Leg Glute Bridge", "why": "Hip extension mechanics without spinal loading.", "tags": ["Glutes", "Isolation", "None"], "guide": "One leg up. Drive hips up with other heel. Squeeze glute."}
                ]
            },
            "CORE_AND_CARDIO": {
                "HIIT": [
                    {"name": "Shadow Boxing (High Intensity)", "why": "Metabolic conditioning. 100% speed punches.", "tags": ["Cardio", "Skill", "None"], "guide": "Non-stop punches. Move feet. Breathe."},
                    {"name": "Burpees (with Pushup)", "why": "Systemic load. Spikes heart rate for EPOC (Fat burn).", "tags": ["Full Body", "Metabolic", "None"], "guide": "Drop, pushup, jump up. Fast pace."},
                    {"name": "Mountain Climbers", "why": "Dynamic core stability under fatigue.", "tags": ["Core", "Cardio", "None"], "guide": "Plank position. Drive knees to chest alternately."}
                ],
                "FLEXION": [
                    {"name": "V-Ups", "why": "Full spinal flexion. Hits Rectus Abdominis through full ROM.", "tags": ["Abs", "Flexion", "None"], "guide": "Touch toes with hands in V shape. Control down."},
                    {"name": "Hollow Body Rocks", "why": "Gymnastic standard. Connects Rib cage to Pelvis.", "tags": ["Abs", "Stability", "None"], "guide": "Lower back glued to floor. Rock slightly."},
                    {"name": "Lying Leg Raise w/ Hip Lift", "why": "Targets lower abs and hip flexors.", "tags": ["Abs", "Flexion", "None"], "guide": "Legs straight up. Lift hips off floor at top."}
                ],
                "ROTATION": [
                    {"name": "Russian Twists (Slow)", "why": "Control. Targets Obliques for rotational power.", "tags": ["Obliques", "Rotation", "None"], "guide": "Feet off floor. Rotate shoulders side to side."},
                    {"name": "Side Plank Hip Dips", "why": "Lateral chain stability.", "tags": ["Obliques", "Lateral", "None"], "guide": "Side plank. Lower hips to floor, drive up."}
                ]
            },
            "WARMUP": {
                "RAMP": [
                    {"name": "Joint Rotations", "why": "Lubricates joints (Neck, Wrists, Hips).", "tags": ["Mobility", "Warmup", "None"], "guide": "Gently rotate neck, wrists, and hips in circles."},
                    {"name": "Cat-Cow", "why": "Mobilizes the spine.", "tags": ["Spine", "Mobility", "None"], "guide": "Hands and knees. Arch back up, then sink down."},
                    {"name": "Arm Circles", "why": "Warms up the shoulder capsule.", "tags": ["Shoulders", "Mobility", "None"], "guide": "Big circles forward and backward."},
                    {"name": "Shadow Boxing (Freestyle)", "why": "Potentiates CNS and raises body temp.", "tags": ["CNS", "Warmup", "None"], "guide": "Visualize an opponent. Keep hands high. Snap the punches."}
                ]
            },
            "COOLDOWN": {
                "PNS": [
                    {"name": "Doorway Pec Stretch", "why": "Opens up the chest after pressing.", "tags": ["Chest", "Stretch", "Doorway"], "guide": "Arm at 90 degrees against door frame. Lean forward."},
                    {"name": "Child's Pose", "why": "Decompresses the spine and stretches lats.", "tags": ["Back", "Stretch", "None"], "guide": "Kneel. Sit back on heels. Reach arms forward."},
                    {"name": "Pigeon Pose", "why": "Deep glute and hip opener.", "tags": ["Hips", "Stretch", "None"], "guide": "One leg forward bent at 90. Back leg straight. Lean over."},
                    {"name": "Box Breathing", "why": "Activates Parasympathetic Nervous System (Recovery).", "tags": ["Breath", "Recovery", "None"], "guide": "Inhale 4s, Hold 4s, Exhale 4s, Hold 4s."}
                ]
            }
        }



    def get_exercises(self, focus, intensity_level="Maintenance"):
        """
        Selects exercises based on focus and intensity.
        Ensures balanced selection for Core (Flexion + Rotation).
        """
        routine = []
        db = self.library

        if focus not in db:
            return []

        # Logic for specific muscle groups
        if focus == "CORE_AND_CARDIO":
            # Core needs balance: Flexion + Rotation + Metabolic
            if "FLEXION" in db[focus]:
                routine.append(random.choice(db[focus]["FLEXION"]))
            if "ROTATION" in db[focus]:
                routine.append(random.choice(db[focus]["ROTATION"]))
            if "HIIT" in db[focus]:
                routine.append(random.choice(db[focus]["HIIT"]))
        
        else:
            # Standard Split: Compound + Isolation
            if "COMPOUND" in db[focus]:
                # Select 2 compounds for volume if intensity is high
                compounds = db[focus]["COMPOUND"]
                routine.append(random.choice(compounds))
                
                if intensity_level == "Progressive Overload":
                     # Try to pick a different second compound
                    second_choice = random.choice(compounds)
                    if second_choice["name"] != routine[0]["name"]:
                        routine.append(second_choice)
            
            if "ISOLATION" in db[focus]:
                routine.append(random.choice(db[focus]["ISOLATION"]))
            
            # Always add a finisher from Cardio
            routine.append(random.choice(db["CORE_AND_CARDIO"]["HIIT"]))

        return routine
