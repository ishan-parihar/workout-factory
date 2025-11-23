import random
from domains.bio_physio.workout.modules.context import Context

class Anatomy:
    def __init__(self):
        # Context-Aware Matrix Database - Evergreen Expansion
        self.EXERCISE_DB = [
            # --- PUSH (Chest/Shoulders/Triceps) ---
            # Calisthenics
            {
                "name": "Explosive Push-Ups",
                "target": "PUSH",
                "mechanic": "HORIZONTAL_PRESS",
                "context": [Context.HOME, Context.PARK, Context.GYM],
                "tier": "POWER",
                "skill_level": "INTERMEDIATE",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Targets Fast-Twitch Type II fibers. Mimics punching power.",
                "guide": "Explode up so hands leave ground. Land soft."
            },
            {
                "name": "Pike Push-Ups",
                "target": "PUSH",
                "mechanic": "VERTICAL_PRESS",
                "context": [Context.HOME, Context.PARK, Context.GYM],
                "tier": "COMPOUND",
                "skill_level": "BEGINNER",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Vertical pressing chain. Essential for Handstand progression.",
                "guide": "Hips high, V-shape. Head touches ground ahead of hands."
            },
            {
                "name": "Handstand Pushup (Wall Assist)",
                "target": "PUSH",
                "mechanic": "VERTICAL_PRESS",
                "context": [Context.HOME, Context.PARK, Context.GYM],
                "tier": "SKILL",
                "skill_level": "ADVANCED",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Elite vertical pressing strength.",
                "guide": "Kick up to wall. Lower head to floor. Press back up."
            },
            {
                "name": "Archer Push-Ups",
                "target": "PUSH",
                "mechanic": "HORIZONTAL_PRESS",
                "context": [Context.HOME, Context.PARK, Context.GYM],
                "tier": "COMPOUND",
                "skill_level": "INTERMEDIATE",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Unilateral load. High mechanical tension.",
                "guide": "One arm straight, one arm bends. Shift weight to bent arm."
            },
            {
                "name": "Pseudo Planche Push-Ups",
                "target": "PUSH",
                "mechanic": "HORIZONTAL_PRESS",
                "context": [Context.HOME, Context.PARK, Context.GYM],
                "tier": "SKILL",
                "skill_level": "ADVANCED",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Anterior deltoid dominance and straight arm strength.",
                "guide": "Fingers point back. Lean forward. Push up maintaining lean."
            },
            {
                "name": "Ring Dips",
                "target": "PUSH",
                "mechanic": "VERTICAL_PRESS",
                "context": [Context.PARK, Context.GYM],
                "tier": "COMPOUND",
                "skill_level": "ADVANCED",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Stabilization demand + pressing strength.",
                "guide": "Rings turned out at top. Deep dip. Lock out."
            },
             {
                "name": "Dips (Bar)",
                "target": "PUSH",
                "mechanic": "VERTICAL_PRESS",
                "context": [Context.PARK, Context.GYM],
                "tier": "COMPOUND",
                "skill_level": "INTERMEDIATE",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "The squat of the upper body.",
                "guide": "Lower until shoulders below elbows. Drive up."
            },
            # Gym
            {
                "name": "Barbell Bench Press",
                "target": "PUSH",
                "mechanic": "HORIZONTAL_PRESS",
                "context": [Context.GYM],
                "tier": "COMPOUND",
                "skill_level": "INTERMEDIATE",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Maximal force production.",
                "guide": "Retract scapula. Lower bar to chest. Drive up."
            },
            {
                "name": "Incline Dumbbell Press",
                "target": "PUSH",
                "mechanic": "HORIZONTAL_PRESS",
                "context": [Context.GYM],
                "tier": "COMPOUND",
                "skill_level": "BEGINNER",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Upper chest development.",
                "guide": "Bench at 30-45 degrees. Press dumbbells up."
            },
            {
                "name": "Overhead Press (Barbell)",
                "target": "PUSH",
                "mechanic": "VERTICAL_PRESS",
                "context": [Context.GYM],
                "tier": "COMPOUND",
                "skill_level": "INTERMEDIATE",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Fundamental strength builder.",
                "guide": "Press bar overhead. Head through the window at top."
            },
            {
                "name": "Cable Flys",
                "target": "PUSH",
                "mechanic": "ISOLATION",
                "context": [Context.GYM],
                "tier": "ISOLATION",
                "skill_level": "BEGINNER",
                "hypertrophy_driver": "METABOLIC_STRESS",
                "why": "Constant tension on pectorals.",
                "guide": "Squeeze chest at center. Control the stretch."
            },
            {
                "name": "Lateral Raises (Cable/DB)",
                "target": "PUSH",
                "mechanic": "ISOLATION",
                "context": [Context.GYM],
                "tier": "ISOLATION",
                "skill_level": "BEGINNER",
                "hypertrophy_driver": "METABOLIC_STRESS",
                "why": "Side delt isolation for width.",
                "guide": "Elbows slightly bent. Raise to shoulder height."
            },
            # Isolation / Accessory
            {
                "name": "Tricep Bows (Tiger Bends)",
                "target": "PUSH",
                "mechanic": "ISOLATION",
                "context": [Context.HOME, Context.PARK, Context.GYM],
                "tier": "ISOLATION",
                "skill_level": "INTERMEDIATE",
                "hypertrophy_driver": "MUSCLE_DAMAGE",
                "why": "Isolates the long head of the tricep.",
                "guide": "Forearms on ground. Push up using only triceps."
            },
            {
                "name": "Skullcrushers",
                "target": "PUSH",
                "mechanic": "ISOLATION",
                "context": [Context.GYM],
                "tier": "ISOLATION",
                "skill_level": "BEGINNER",
                "hypertrophy_driver": "MUSCLE_DAMAGE",
                "why": "Tricep mass builder.",
                "guide": "Bar to forehead. Extend arms."
            },

            # --- PULL (Back/Biceps/Rear Delts) ---
            # Calisthenics
            {
                "name": "Pull-Ups",
                "target": "PULL",
                "mechanic": "VERTICAL_PULL",
                "context": [Context.PARK, Context.GYM],
                "tier": "COMPOUND",
                "skill_level": "INTERMEDIATE",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "King of back exercises.",
                "guide": "Chin over bar. Full extension at bottom."
            },
            {
                "name": "Muscle-Up",
                "target": "PULL",
                "mechanic": "VERTICAL_PULL",
                "context": [Context.PARK, Context.GYM],
                "tier": "SKILL",
                "skill_level": "ADVANCED",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Explosive pulling power + transition mechanics.",
                "guide": "Explosive pull to chest. Transition wrists. Press out."
            },
            {
                "name": "Front Lever Tucks",
                "target": "PULL",
                "mechanic": "ISOMETRIC",
                "context": [Context.PARK, Context.GYM],
                "tier": "SKILL",
                "skill_level": "ADVANCED",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Straight arm scapular strength.",
                "guide": "Hang. Tuck knees to chest. Lean back until horizontal."
            },
            {
                "name": "Australian Pull-Ups (Inverted Rows)",
                "target": "PULL",
                "mechanic": "HORIZONTAL_PULL",
                "context": [Context.PARK, Context.GYM],
                "tier": "COMPOUND",
                "skill_level": "BEGINNER",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Horizontal pulling strength.",
                "guide": "Hang under bar. Pull chest to bar."
            },
            {
                "name": "Floor Sliders / Pulls",
                "target": "PULL",
                "mechanic": "HORIZONTAL_PULL",
                "context": [Context.HOME],
                "tier": "COMPOUND",
                "skill_level": "BEGINNER",
                "hypertrophy_driver": "METABOLIC_STRESS",
                "why": "Lying prone, pull body forward using lats against floor friction.",
                "guide": "Slide on floor. Pull body forward with hands."
            },
            # Gym
            {
                "name": "Barbell Rows",
                "target": "PULL",
                "mechanic": "HORIZONTAL_PULL",
                "context": [Context.GYM],
                "tier": "COMPOUND",
                "skill_level": "INTERMEDIATE",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Thickens the back.",
                "guide": "Bent over. Pull bar to hips. Squeeze back."
            },
            {
                "name": "Lat Pulldowns",
                "target": "PULL",
                "mechanic": "VERTICAL_PULL",
                "context": [Context.GYM],
                "tier": "COMPOUND",
                "skill_level": "BEGINNER",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Vertical pull volume.",
                "guide": "Pull bar to upper chest. Control return."
            },
            {
                "name": "Face Pulls",
                "target": "PULL",
                "mechanic": "ISOLATION",
                "context": [Context.GYM],
                "tier": "ISOLATION",
                "skill_level": "BEGINNER",
                "hypertrophy_driver": "METABOLIC_STRESS",
                "why": "Rotator cuff health and rear delts.",
                "guide": "Pull rope to face. External rotation at end."
            },
            {
                "name": "Dumbbell Pullovers",
                "target": "PULL",
                "mechanic": "ISOLATION",
                "context": [Context.GYM],
                "tier": "ISOLATION",
                "skill_level": "INTERMEDIATE",
                "hypertrophy_driver": "MUSCLE_DAMAGE",
                "why": "Lat stretch under load.",
                "guide": "Lying on bench. Lower DB behind head. Pull over."
            },
            # Isolation
            {
                "name": "Reverse Snow Angels",
                "target": "PULL",
                "mechanic": "ISOLATION",
                "context": [Context.HOME, Context.PARK, Context.GYM],
                "tier": "ISOLATION",
                "skill_level": "BEGINNER",
                "hypertrophy_driver": "METABOLIC_STRESS",
                "why": "Time under tension for Rhomboids and Rear Delts.",
                "guide": "Face down. Arms sweep from hips to overhead. Don't touch floor."
            },
            {
                "name": "Bicep Curls (Barbell/DB)",
                "target": "PULL",
                "mechanic": "ISOLATION",
                "context": [Context.GYM],
                "tier": "ISOLATION",
                "skill_level": "BEGINNER",
                "hypertrophy_driver": "METABOLIC_STRESS",
                "why": "Direct bicep work.",
                "guide": "Curl weight up. Squeeze. Lower slowly."
            },

            # --- LEGS (Quads/Hams/Glutes) ---
            # Calisthenics / MMA
            {
                "name": "Bulgarian Split Squat",
                "target": "LEGS",
                "mechanic": "SQUAT",
                "context": [Context.HOME, Context.PARK, Context.GYM],
                "tier": "COMPOUND",
                "skill_level": "INTERMEDIATE",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "The King of legs. Fixes imbalances.",
                "guide": "Rear foot elevated. Deep lunge. Keep torso upright."
            },
            {
                "name": "Shrimp Squat",
                "target": "LEGS",
                "mechanic": "SQUAT",
                "context": [Context.HOME, Context.PARK, Context.GYM],
                "tier": "COMPOUND",
                "skill_level": "ADVANCED",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Quads/Patellar tendon resilience.",
                "guide": "Hold one foot behind. Squat on other leg. Knee touches floor."
            },
            {
                "name": "Pistol Squat",
                "target": "LEGS",
                "mechanic": "SQUAT",
                "context": [Context.HOME, Context.PARK, Context.GYM],
                "tier": "SKILL",
                "skill_level": "ADVANCED",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Single leg mastery.",
                "guide": "One leg straight out. Squat deep on other leg."
            },
            {
                "name": "540 Tornado Kick",
                "target": "LEGS",
                "mechanic": "EXPLOSIVE_ROTATION",
                "context": [Context.PARK],
                "tier": "SKILL",
                "skill_level": "ADVANCED",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Dynamic power and coordination.",
                "guide": "Spin, jump, kick. Land on kicking leg."
            },
            {
                "name": "Jump Lunges",
                "target": "LEGS",
                "mechanic": "EXPLOSIVE",
                "context": [Context.HOME, Context.PARK, Context.GYM],
                "tier": "CONDITIONING",
                "skill_level": "INTERMEDIATE",
                "hypertrophy_driver": "METABOLIC_STRESS",
                "why": "Explosive endurance.",
                "guide": "Lunge, jump, switch legs in air."
            },
            # Gym
            {
                "name": "Barbell Squat",
                "target": "LEGS",
                "mechanic": "SQUAT",
                "context": [Context.GYM],
                "tier": "COMPOUND",
                "skill_level": "INTERMEDIATE",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Absolute leg strength.",
                "guide": "Bar on back. Hips back and down. Knees out."
            },
            {
                "name": "Deadlift",
                "target": "LEGS",
                "mechanic": "HINGE",
                "context": [Context.GYM],
                "tier": "COMPOUND",
                "skill_level": "INTERMEDIATE",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Posterior chain dominance.",
                "guide": "Lift bar from floor. Hips drive forward. Lock out."
            },
            {
                "name": "Leg Press",
                "target": "LEGS",
                "mechanic": "SQUAT",
                "context": [Context.GYM],
                "tier": "COMPOUND",
                "skill_level": "BEGINNER",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Volume loading for quads without spinal load.",
                "guide": "Feet shoulder width. Lower deep. Press up."
            },
            {
                "name": "Leg Curls (Machine)",
                "target": "LEGS",
                "mechanic": "ISOLATION",
                "context": [Context.GYM],
                "tier": "ISOLATION",
                "skill_level": "BEGINNER",
                "hypertrophy_driver": "METABOLIC_STRESS",
                "why": "Hamstring isolation.",
                "guide": "Curl heels to butt. Control eccentric."
            },
            {
                "name": "Nordic Hamstring Negatives",
                "target": "LEGS",
                "mechanic": "HINGE",
                "context": [Context.HOME, Context.PARK, Context.GYM],
                "tier": "ISOLATION",
                "skill_level": "ADVANCED",
                "hypertrophy_driver": "MUSCLE_DAMAGE",
                "why": "Bulletproofs hamstrings.",
                "guide": "Anchor feet. Lower torso slowly. Catch with hands."
            },

            # --- CORE & CARDIO ---
            {
                "name": "Shadow Boxing (High Intensity)",
                "target": "CORE_AND_CARDIO",
                "mechanic": "HIIT",
                "context": [Context.HOME, Context.PARK, Context.GYM],
                "tier": "CONDITIONING",
                "skill_level": "BEGINNER",
                "hypertrophy_driver": "METABOLIC_STRESS",
                "why": "Metabolic conditioning.",
                "guide": "Non-stop punches. Move feet. Breathe."
            },
            {
                "name": "Sprawl-to-Brawl",
                "target": "CORE_AND_CARDIO",
                "mechanic": "HIIT",
                "context": [Context.PARK, Context.GYM], # Needs space
                "tier": "CONDITIONING",
                "skill_level": "INTERMEDIATE",
                "hypertrophy_driver": "METABOLIC_STRESS",
                "why": "MMA specific conditioning. Takedown defense.",
                "guide": "Drop hips to floor (Sprawl). Pop up. Throw 1-2 combo."
            },
            {
                "name": "Sprints",
                "target": "CORE_AND_CARDIO",
                "mechanic": "HIIT",
                "context": [Context.PARK],
                "tier": "CONDITIONING",
                "skill_level": "INTERMEDIATE",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Maximal output.",
                "guide": "Run as fast as possible."
            },
            {
                "name": "Rowing Machine",
                "target": "CORE_AND_CARDIO",
                "mechanic": "HIIT",
                "context": [Context.GYM],
                "tier": "CONDITIONING",
                "skill_level": "BEGINNER",
                "hypertrophy_driver": "METABOLIC_STRESS",
                "why": "Full body conditioning.",
                "guide": "Drive with legs, pull with arms."
            },
            {
                "name": "Hanging Leg Raises",
                "target": "CORE_AND_CARDIO",
                "mechanic": "FLEXION",
                "context": [Context.PARK, Context.GYM],
                "tier": "CORE",
                "skill_level": "INTERMEDIATE",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Lower abs and hip flexors.",
                "guide": "Hang from bar. Lift legs to bar. Control down."
            },
            {
                "name": "Dragon Flags",
                "target": "CORE_AND_CARDIO",
                "mechanic": "ISOMETRIC",
                "context": [Context.HOME, Context.PARK, Context.GYM], # Needs bench or floor anchor
                "tier": "CORE",
                "skill_level": "ADVANCED",
                "hypertrophy_driver": "MECHANICAL_TENSION",
                "why": "Bruce Lee's favorite. Total core tension.",
                "guide": "Lying on back. Lift entire body up on shoulders. Lower slowly."
            },
            {
                "name": "Russian Twists",
                "target": "CORE_AND_CARDIO",
                "mechanic": "ROTATION",
                "context": [Context.HOME, Context.PARK, Context.GYM],
                "tier": "CORE",
                "skill_level": "BEGINNER",
                "hypertrophy_driver": "METABOLIC_STRESS",
                "why": "Rotational control.",
                "guide": "Feet off floor. Rotate shoulders side to side."
            }
        ]

    def get_exercises(self, focus, context, intensity_level="Maintenance", user_skill="INTERMEDIATE"):
        """
        Selects exercises based on focus, context, intensity, and skill level.
        """
        # Filter DB by Focus, Context, and Skill Level
        # Note: Advanced users can do Intermediate/Beginner stuff, but Beginners shouldn't do Advanced.
        allowed_skills = ["BEGINNER"]
        if user_skill == "INTERMEDIATE":
            allowed_skills.append("INTERMEDIATE")
        elif user_skill == "ADVANCED":
            allowed_skills.extend(["INTERMEDIATE", "ADVANCED"])

        available = [
            ex for ex in self.EXERCISE_DB 
            if (ex["target"] == focus or (focus == "PULL_NO_BAR" and ex["target"] == "PULL"))
            and context in ex["context"]
            and ex["skill_level"] in allowed_skills
        ]
        
        routine = []
        
        # 1. Skill Slot (Home/Park only)
        if context in [Context.HOME, Context.PARK] and intensity_level != "Recovery":
            skills = [ex for ex in available if ex["tier"] == "SKILL"]
            if skills:
                routine.append(random.choice(skills))

        # 2. Compound / Power (Priority for Gym)
        compounds = [ex for ex in available if ex["tier"] in ["COMPOUND", "POWER"]]
        if compounds:
            # Pick 1-2 compounds
            c1 = random.choice(compounds)
            routine.append(c1)
            
            if intensity_level == "Progressive Overload" and len(compounds) > 1:
                remaining = [c for c in compounds if c["name"] != c1["name"]]
                if remaining:
                    routine.append(random.choice(remaining))

        # 3. Isolation / Accessory
        isolations = [ex for ex in available if ex["tier"] == "ISOLATION"]
        if isolations:
            routine.append(random.choice(isolations))
            
        # 4. Core/Cardio Finisher (if not already Core day)
        if focus != "CORE_AND_CARDIO":
            finishers = [
                ex for ex in self.EXERCISE_DB 
                if ex["target"] == "CORE_AND_CARDIO" 
                and ex["tier"] == "CONDITIONING"
                and context in ex["context"]
            ]
            if finishers:
                routine.append(random.choice(finishers))
        else:
            # For Core day, ensure we have Flexion + Rotation
            flexion = [ex for ex in available if ex["mechanic"] == "FLEXION"]
            rotation = [ex for ex in available if ex["mechanic"] == "ROTATION"]
            isometric = [ex for ex in available if ex["mechanic"] == "ISOMETRIC"]
            
            if flexion: routine.append(random.choice(flexion))
            if rotation: routine.append(random.choice(rotation))
            if isometric and random.random() > 0.5: routine.append(random.choice(isometric))
            
            # Add conditioning if not already present
            cond = [ex for ex in available if ex["tier"] == "CONDITIONING"]
            if cond: routine.append(random.choice(cond))

        return routine

    def get_warmup(self, focus, context):
        """
        Targeted RAMP Protocol
        """
        warmup = []
        
        # 1. Raise (Pulse Raiser)
        if context == Context.GYM:
            warmup.append({"name": "Rowing Machine / Jump Rope", "why": "General body temp raise.", "guide": "2 mins light pace."})
        else:
            warmup.append({"name": "Shadow Boxing", "why": "General body temp raise.", "guide": "2 mins moving around."})
            
        # 2. Mobilize (Joints) - Targeted
        if focus == "PUSH":
            warmup.append({"name": "Shoulder Dislocates", "why": "Open shoulder girdle.", "guide": "Use stick or towel. Up and over."})
            warmup.append({"name": "Wrist Rocks", "why": "Prep wrists for loading.", "guide": "Hands on floor, rock forward/back."})
        elif focus == "LEGS":
            warmup.append({"name": "Hip 90/90 Switches", "why": "Hip internal/external rotation.", "guide": "Sit on floor. Rotate knees side to side."})
            if context == Context.PARK:
                warmup.append({"name": "Leg Swings", "why": "Dynamic hamstring stretch.", "guide": "Swing leg forward/back."})
        elif focus == "PULL" or focus == "PULL_NO_BAR":
            if context == Context.HOME:
                warmup.append({"name": "Floor Angels", "why": "Scapular activation.", "guide": "Lying on back. Arms slide up and down."})
            else:
                warmup.append({"name": "Scapular Pull-Ups", "why": "Prep for vertical pulling.", "guide": "Hang from bar. Shrug shoulders down."})
        
        # 3. Potentiate (CNS)
        warmup.append({"name": "Explosive Jumps/Claps", "why": "Wake up the nervous system.", "guide": "3-5 max effort reps."})
        
        return warmup

    def get_cooldown(self, focus):
        """
        Targeted PNS (Parasympathetic) Reset
        """
        cooldown = []
        
        # Breath work is universal
        cooldown.append({"name": "Box Breathing", "why": "Switch to recovery mode.", "guide": "Inhale 4, Hold 4, Exhale 4, Hold 4."})
        
        # Targeted Static Stretching
        if focus == "PUSH":
            cooldown.append({"name": "Doorway/Wall Pec Stretch", "why": "Open chest.", "guide": "Arm against wall. Turn away."})
        elif focus == "LEGS":
            cooldown.append({"name": "Pigeon Pose", "why": "Deep glute stretch.", "guide": "Leg bent under body. Lean forward."})
        elif focus == "PULL" or focus == "PULL_NO_BAR":
            cooldown.append({"name": "Lat Hang / Child's Pose", "why": "Decompress spine and lats.", "guide": "Hang from bar OR sit back on heels."})
            
        return cooldown
