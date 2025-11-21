import time
import os
import sys
import subprocess
import shutil
import random

# --- CONFIGURATION ---
ROUNDS = 3
ROUND_REST = 90
TRANSITION_TIME = 15
# ---------------------

MOTIVATION = [
    "Legs feed the wolf!",
    "Drive through the heel!",
    "Embrace the burn, that's the growth!",
    "Don't lock out! Keep the tension!",
    "Control the negative!",
    "Your mind gives up before your legs do!",
    "Think of the results!",
    "Explosive power on the way up!",
    "Stability is strength!",
    "Deep breath, brace the core!",
    "Earn that rest period!",
    "Pain is temporary, pride is forever!",
    "Shut up and squat!"
]

COLORS = {
    "HEADER": "\u001B[95m",
    "BLUE": "\u001B[94m",
    "CYAN": "\u001B[96m",
    "GREEN": "\u001B[92m",
    "WARNING": "\u001B[93m",
    "FAIL": "\u001B[91m",
    "BOLD": "\u001B[1m",
    "UNDERLINE": "\u001B[4m",
    "ENDC": "\u001B[0m"
}

def get_term_width():
    return shutil.get_terminal_size((80, 20)).columns

def is_tool_installed(name):
    return shutil.which(name) is not None

def acquire_lock():
    if is_tool_installed("termux-wake-lock"):
        subprocess.run(["termux-wake-lock"], check=False)

def release_lock():
    if is_tool_installed("termux-wake-unlock"):
        subprocess.run(["termux-wake-unlock"], check=False)

def trainer_speak(text):
    if is_tool_installed("termux-tts-speak"):
        try:
            subprocess.Popen(
                ["termux-tts-speak", text],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        except Exception:
            pass

def trainer_notify(title, content):
    if is_tool_installed("termux-notification"):
        try:
            subprocess.Popen([
                "termux-notification", 
                "--title", title, 
                "--content", content, 
                "--id", "1",
                "--alert-once"
            ], 
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL, 
            stderr=subprocess.DEVNULL)
        except Exception:
            pass

def trainer_vibrate(duration_ms=500):
    if is_tool_installed("termux-vibrate"):
        try:
            subprocess.Popen(
                ["termux-vibrate", "-d", str(duration_ms), "-f"],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        except Exception:
            pass

def clear_screen():
    print("\u001B[H\u001B[J", end="")

def print_centered(text, color_code="", style_code=""):
    width = get_term_width()
    clean_text = text.replace(COLORS["HEADER"], "").replace(COLORS["ENDC"], "")
    padding = max(0, (width - len(clean_text)) // 2)
    print(f"{' ' * padding}{color_code}{style_code}{text}{COLORS['ENDC']}")

def print_separator():
    width = get_term_width()
    print(f"{COLORS['CYAN']}{'=' * width}{COLORS['ENDC']}")

def countdown_timer(duration, title, subtitle="", next_up="", is_rest=False):
    width = get_term_width()
    trainer_notify(title, subtitle)
    
    # New Logic: Track current quote to display in TUI
    active_quote = ""
    motivation_spoken = False
    halfway_point = duration // 2
    
    for remaining in range(duration, -1, -1):
        clear_screen()
        print_separator()
        print("")
        print_centered(title, COLORS["HEADER"], COLORS["BOLD"])
        print("")
        
        if subtitle:
            if len(subtitle) > width:
                parts = [subtitle[i:i+width] for i in range(0, len(subtitle), width)]
                for p in parts:
                    print_centered(p, COLORS["WARNING"])
            else:
                print_centered(subtitle, COLORS["WARNING"])
        
        print("")
        
        # --- MOTIVATION DISPLAY AREA ---
        if active_quote:
            print_centered(f'"{active_quote}"', COLORS["CYAN"], "\u001B[3m") # Italic
        else:
            print("") # Spacer if no quote yet
        # -------------------------------

        print("")
        
        time_color = COLORS["GREEN"]
        if remaining <= 10: time_color = COLORS["WARNING"]
        if remaining <= 3: time_color = COLORS["FAIL"]
        
        print_centered(f"{remaining}s", time_color, "\u001B[1;4m")
        print("")
        
        percent = remaining / duration if duration > 0 else 0
        bar_width = min(width - 4, 40)
        filled = int(bar_width * percent)
        bar = "█" * filled + "░" * (bar_width - filled)
        print_centered(f"[{bar}]", time_color)
        
        print("")
        if next_up:
            print_centered("COMING UP:", COLORS["BLUE"])
            print_centered(next_up, COLORS["BOLD"])

        # Events
        if remaining == duration and duration > 5 and not is_rest:
            pass
        elif 0 < remaining <= 3:
            trainer_speak(str(remaining))
            trainer_vibrate(150)
        elif remaining == 10 and duration >= 30:
            trainer_speak("Ten seconds left")
        elif remaining == 30 and duration >= 50:
            trainer_speak("Thirty seconds")

        # Motivation Trigger
        if not is_rest and not motivation_spoken and duration > 30 and remaining == halfway_point:
            quote = random.choice(MOTIVATION)
            active_quote = quote  # Set for display
            trainer_speak(quote)
            motivation_spoken = True

        sys.stdout.flush()
        if remaining > 0:
            time.sleep(1)
    
    trainer_vibrate(800)

def run_workout():
    acquire_lock()
    
    # IRON PILLARS PROTOCOL
    workout_plan = [
        {
            "name": "Bulgarian Split Squat (L)", 
            "time": 45, 
            "phase": "UNILATERAL", 
            "note": "L Foot fwd. Drop back knee deep. Chest up."
        },
        {
            "name": "Bulgarian Split Squat (R)", 
            "time": 45, 
            "phase": "UNILATERAL", 
            "note": "R Foot fwd. Drive thru heel."
        },
        {
            "name": "Nordic Negatives / Sliders", 
            "time": 45, 
            "phase": "ECCENTRIC", 
            "note": "Lower SLOWLY (3-4s). Catch yourself. Push up."
        },
        {
            "name": "Single-Leg Glute Bridge (L)", 
            "time": 40, 
            "phase": "POSTERIOR", 
            "note": "Drive hip high. Squeeze glute at top."
        },
        {
            "name": "Single-Leg Glute Bridge (R)", 
            "time": 40, 
            "phase": "POSTERIOR", 
            "note": "Don't arch back. Use the glute."
        },
        {
            "name": "Calf Raises", 
            "time": 60, 
            "phase": "ISOLATION", 
            "note": "Full stretch at bottom. 1s hold at top."
        }
    ]

    try:
        clear_screen()
        print_separator()
        print_centered("IRON PILLARS", COLORS["CYAN"], COLORS["BOLD"])
        print_centered("Focus: Unilateral Load & Control", COLORS["BLUE"])
        print_separator()
        
        print("")
        print_centered("Checking Audio...", COLORS["WARNING"])
        trainer_speak("Leg day. Time to separate the weak from the strong.")
        time.sleep(2)
        
        print("")
        print_centered("Press ENTER to Start", COLORS["GREEN"], COLORS["BOLD"])
        input()

        trainer_speak("Starting in 5. Get your elevation ready.")
        countdown_timer(5, "GET READY", "Setup for Split Squat", next_up=workout_plan[0]['name'])

        for r in range(1, ROUNDS + 1):
            trainer_speak(f"Round {r} of {ROUNDS}")
            
            for i, exercise in enumerate(workout_plan):
                current_name = exercise['name']
                current_note = exercise['note']
                current_time = exercise['time']
                current_phase = exercise['phase']
                
                if i < len(workout_plan) - 1:
                    next_name = workout_plan[i+1]['name']
                elif r < ROUNDS:
                    next_name = "Round Rest"
                else:
                    next_name = "Workout Complete"

                if i == 0 or (i > 0 and exercise['phase'] != workout_plan[i-1]['phase']):
                    trainer_speak(f"{current_phase} Phase")
                    time.sleep(1)

                header = f"R{r} | {current_name}"
                trainer_speak(f"Go. {current_name}")
                
                countdown_timer(current_time, header, current_note, next_up=next_name)
                
                if not (r == ROUNDS and i == len(workout_plan) - 1):
                    if i < len(workout_plan) - 1:
                        trainer_speak("Rest. Next exercise.")
                        countdown_timer(TRANSITION_TIME, "TRANSITION", f"Get ready for {next_name}", next_up=next_name, is_rest=True)

            if r < ROUNDS:
                trainer_speak(f"Round {r} complete. Walk it off.")
                countdown_timer(ROUND_REST, "ROUND RECOVERY", "Shake out legs. Hydrate.", next_up=workout_plan[0]['name'], is_rest=True)
                trainer_vibrate(1000) 
                time.sleep(0.5)
                trainer_vibrate(1000)

        clear_screen()
        print_separator()
        print_centered("WORKOUT COMPLETE", COLORS["GREEN"], COLORS["BOLD"])
        print_centered("You survived. Well done.", COLORS["CYAN"])
        print_separator()
        
        trainer_speak("Workout complete. Eat big now.")
        trainer_vibrate(500)
        time.sleep(0.2)
        trainer_vibrate(1000)
        time.sleep(5)

    except KeyboardInterrupt:
        print("")

        print_centered("Workout Cancelled", COLORS["FAIL"])
        trainer_speak("Workout cancelled.")
    finally:
        release_lock()
        print("\u001B[0m")

if __name__ == "__main__":
    run_workout()