#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Suppress Pygame Support Prompt
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
# Suppress Rich CPR warning for terminals that don't support it
os.environ['RICH_CPR'] = "0"

import time
import sys
from datetime import datetime
from rich.live import Live
from rich.console import Console
from domains.bio_physio.workout.internal.database import Database
from domains.bio_physio.workout.internal.engine import WorkoutEngine
from domains.bio_physio.workout.modules.bio_state import BioSensor
from domains.bio_physio.workout.modules.neuro import CNSPrimer
from domains.bio_physio.workout.ui.hardware import Hardware
from domains.bio_physio.workout.ui.tui import Dashboard, InputHandler
from domains.bio_physio.workout.ui.voice import VoiceEngine
from domains.bio_physio.workout.ui.keyboard_input import KeyboardInputHandler
from domains.bio_physio.workout.modules.context import ContextManager

def pause_aware_sleep(keyboard_handler, voice, check_interval=0.1):
    """
    Sleep function that respects pause state.
    Returns True if should continue, False if cancelled.
    Handles pause/resume voice announcements.
    
    CRITICAL: Only call this when we want to handle pauses.
    Don't call during warmup initialization or setup phases.
    """
    was_paused = False
    pause_start = None
    total_pause_time = 0
    
    # Only process pause if we're actually in an active workout phase
    while keyboard_handler.get_pause_state():
        if not was_paused:
            voice.speak("Workout paused")
            was_paused = True
            pause_start = time.time()
        time.sleep(check_interval)
    
    if was_paused:
        total_pause_time = time.time() - pause_start
        voice.speak("Resuming")
        
    time.sleep(check_interval)
    return total_pause_time

def run_system():
    # 1. Initialize System
    console = Console()
    with console.status("[bold green]Initializing System...[/]", spinner="dots"):
        hardware = Hardware()
        db = Database()
        engine = WorkoutEngine(db)
        input_handler = InputHandler()
        bio_sensor = BioSensor(input_handler)
        neuro = CNSPrimer()
        voice = VoiceEngine()
        dashboard = Dashboard()
        context_manager = ContextManager()
        keyboard_handler = KeyboardInputHandler()
        
        # Connect Voice to Dashboard
        voice.set_caption_callback(dashboard.set_caption)
        # Removed unnecessary delay - voice is non-blocking 

    # 2. Input Phase (Questionary)
    input_handler.clear()
    input_handler.header("SYSTEM CALIBRATION")
    
    # Context Selection
    context = context_manager.get_context_from_user(input_handler)
    
    bio_data = bio_sensor.collect_data()
    readiness = bio_sensor.calculate_readiness(bio_data)
    
    # 3. Generate Plan
    plan = engine.generate_routine(bio_data, readiness, context)
    
    # Safety Warning
    if plan.get('safety_warning'):
        print(f"\n[WARNING] {plan['safety_warning']}")
        time.sleep(2)

    # Bio-Diagnostics Display
    diagnostics = plan.get('diagnostics', [])
    if diagnostics:
        print("\n[BIO-DIAGNOSTICS PROTOCOLS]")
        for protocol in diagnostics:
            print(f"  > {protocol}")
        print("\nPress Enter to acknowledge and begin workout...")
        input()
    
    # Mindfulness Check (before CNS primer)
    neuro.check_mindfulness(input_handler, bio_data)
    
    # CNS Priming (if needed based on stress/readiness)
    neuro_success = neuro.run_primer(voice, input_handler, bio_data, readiness)
    
    # If CNS primer failed, extend warmup duration
    if not neuro_success:
        # Extend warmup by adding extra rounds or time
        plan['config']['work'] = max(30, plan['config']['work'] - 10)  # Reduce work time but extend warmup
        console.print("[yellow]Extended warmup due to low focus state.[/yellow]")
        time.sleep(2)

    # Start keyboard listener only after text input phase completes
    console.print("[dim]Press [bold]SPACEBAR[/] to pause/resume workout[/]\n") 
    keyboard_handler.start()

    # 4. Execution Phase (Rich Live Dashboard)
    cfg = plan['config']
    exercises = plan['exercises']
    warmup = plan['warmup']
    cooldown = plan['cooldown']
    
    # Log Entry Setup
    log_entry = {
        "date": str(datetime.now()),
        "focus": plan['focus'],
        "config": cfg,
        "exercises_performed": [ex['name'] for ex in exercises],
        "rpe": 0,
        "bio_data": bio_data,
        "readiness": readiness,
        "intensity": plan['intensity'],
        "calibration": plan['calibration'],
        "status": "Incomplete"
    }

    try:
        # Reduce refresh rate to prevent lag, disable CPR to avoid warnings
        with Live(dashboard.get_renderable(), refresh_per_second=5, screen=True, redirect_stderr=False) as live:
            # Intro
            voice.speak(f"Welcome to the Iron Temple. Today's focus is {plan['focus']}. Mode: {plan['intensity']}.")
            # Give voice a moment to start, but don't block - it plays in background
            time.sleep(0.5)

            # --- PHASE 1: WARMUP (RAMP) ---
            voice.speak("Phase 1: RAMP Warmup. Mobilize and Potentiate.")
            voice.speak("Warmup sequence initiated.")
            
            # Reset pause state to ensure clean warmup start
            keyboard_handler.reset_pause()
            
            for ex in warmup:
                # Enhanced warmup announcement with explanation
                voice.speak(f"Perform {ex['name']}")
                voice.speak(f"{ex['name']}: {ex['why']}")
                voice.speak("Focus on form over speed. Quality beats quantity.")
                
                # Fixed duration for warmup moves
                duration = 30 
                start_time = time.time()
                total_pause_time = 0
                last_update_time = 0
                coach_cues_given = False
                
                while time.time() - start_time - total_pause_time < duration:
                    # Check for pause (but don't announce during warmup initialization)
                    is_paused = keyboard_handler.get_pause_state()
                    if is_paused:
                        # During warmup, just track time but don't announce pause messages
                        pause_start = time.time()
                        while keyboard_handler.get_pause_state():
                            time.sleep(0.1)
                        pause_duration = time.time() - pause_start
                        total_pause_time += pause_duration
                    
                    elapsed = time.time() - start_time - total_pause_time
                    remaining = int(duration - elapsed)
                    current_time = time.time()
                    
                    # Give coach cues during warmup
                    if not coach_cues_given and elapsed > 10:
                        voice.speak("Breathe steadily. In on effort, out on release.")
                        coach_cues_given = True
                    
                    # Only update dashboard every 0.2 seconds to reduce lag
                    if current_time - last_update_time >= 0.2:
                        dashboard.update(
                            focus=plan['focus'],
                            readiness=readiness,
                            current_ex=ex['name'],
                            next_ex="Warmup Sequence",
                            note=ex['why'],
                            guide=ex.get('guide', ''),
                            time_left=remaining,
                            total_time=duration,
                            status="WARMUP",
                            is_paused=is_paused
                        )
                        live.update(dashboard.get_renderable())
                        last_update_time = current_time
                    time.sleep(0.1)
            
            voice.speak("Warmup complete. Prepare for the work.")
            # Brief pause to let voice announcement start
            time.sleep(0.5)

            # --- PHASE 2: THE WORK ---
            voice.speak("Work phase begins. Engage full intensity.")
            for r in range(1, cfg['rounds'] + 1):
                voice.speak(f"Round {r}")
                voice.speak("Push your limits today.")
                
                for i, ex in enumerate(exercises):
                    # Determine Next
                    if i < len(exercises) - 1:
                        next_ex = exercises[i+1]['name']
                    elif r < cfg['rounds']:
                        next_ex = f"Round {r+1} - {exercises[0]['name']}"
                    else:
                        next_ex = "Cooldown Phase"

                    # Countdown with comprehensive trainer coaching
                    voice.speak(f"Get ready for {ex['name']}. 3, 2, 1, Go.")
                    voice.speak(f"{ex['name']}: {ex['why']}")
                    voice.speak("Execute each rep with perfect form.")
                    voice.speak("Control the movement. No momentum cheating.")
                    
                    # Work Timer Loop
                    duration = cfg['work']
                    start_time = time.time()
                    total_pause_time = 0
                    ten_second_warning_given = False
                    mid_work_coaching_given = False
                    last_update_time = 0
                    coach_timer_start = time.time()
                    
                    while time.time() - start_time - total_pause_time < duration:
                        # Check for pause using pause_aware_sleep (handles both detection and announcement)
                        pause_duration = pause_aware_sleep(keyboard_handler, voice)
                        if pause_duration > 0:
                            total_pause_time += pause_duration
                        
                        elapsed = time.time() - start_time - total_pause_time
                        remaining = int(duration - elapsed)
                        current_time = time.time()
                        
                        # Give mid-work coaching every 15 seconds
                        if not mid_work_coaching_given and elapsed > duration * 0.4:
                            coaching_cues = [
                                "Feel the target muscles working.",
                                "Use full range of motion. No partial reps.",
                                "Brace your core. Stability creates strength.",
                                "Squeeze and contract the target muscles.",
                                "Stay present in the moment. One rep at a time."
                            ]
                            import random
                            voice.speak(random.choice(coaching_cues))
                            mid_work_coaching_given = True
                        
                        # Only update dashboard every 0.2 seconds to reduce lag
                        if current_time - last_update_time >= 0.2:
                            dashboard.update(
                                focus=plan['focus'],
                                readiness=readiness,
                                current_ex=ex['name'],
                                next_ex=next_ex,
                                note=ex['why'],
                                guide=ex.get('guide', ''),
                                time_left=remaining,
                                total_time=duration,
                                status=plan['intensity'],
                                is_paused=is_paused
                            )
                            live.update(dashboard.get_renderable())
                            last_update_time = current_time
                        
                        # Voice cues (only announce once when reaching 10 seconds)
                        if remaining == 10 and not ten_second_warning_given:
                             voice.speak("Ten seconds")
                             voice.speak("Strong finish. You're almost there.")
                             voice.speak("Champions are made in the difficult moments.")
                             ten_second_warning_given = True
                        
                        time.sleep(0.1)

                    # Rest Period
                    if i < len(exercises) - 1:
                        voice.speak("Rest")
                        
                        rest_dur = 15
                        start_rest = time.time()
                        total_pause_time = 0
                        last_update_time = 0
                        
                        while time.time() - start_rest - total_pause_time < rest_dur:
                            # Check for pause using pause_aware_sleep (handles both detection and announcement)
                            pause_duration = pause_aware_sleep(keyboard_handler, voice)
                            if pause_duration > 0:
                                total_pause_time += pause_duration
                            
                            elapsed = time.time() - start_rest - total_pause_time
                            remaining = int(rest_dur - elapsed)
                            current_time = time.time()
                            
                            # Only update dashboard every 0.2 seconds to reduce lag
                            if current_time - last_update_time >= 0.2:
                                dashboard.update(
                                    focus=plan['focus'],
                                    readiness=readiness,
                                    current_ex="REST / TRANSITION",
                                    next_ex=next_ex,
                                    note="Breathe. Get Set.",
                                    guide="",
                                    time_left=remaining,
                                    total_time=rest_dur,
                                    status="REST",
                                    is_paused=is_paused
                                )
                                live.update(dashboard.get_renderable())
                                last_update_time = current_time
                            time.sleep(0.1)
                
                # Round Rest
                if r < cfg['rounds']:
                    voice.speak("Round complete")
                    voice.speak("Recovery phase. Active rest mode.")
                    rest_dur = cfg['rest']
                    start_rest = time.time()
                    total_pause_time = 0
                    last_update_time = 0
                    
                    while time.time() - start_rest - total_pause_time < rest_dur:
                        # Check for pause using pause_aware_sleep (handles both detection and announcement)
                        pause_duration = pause_aware_sleep(keyboard_handler, voice)
                        if pause_duration > 0:
                            total_pause_time += pause_duration
                        
                        elapsed = time.time() - start_rest - total_pause_time
                        remaining = int(rest_dur - elapsed)
                        current_time = time.time()
                        
                        # Only update dashboard every 0.2 seconds to reduce lag
                        if current_time - last_update_time >= 0.2:
                            dashboard.update(
                                focus=plan['focus'],
                                readiness=readiness,
                                current_ex="ROUND RECOVERY",
                                next_ex=f"Round {r+1}",
                                note="Hydrate. Shake out tension.",
                                guide="",
                                time_left=remaining,
                                total_time=rest_dur,
                                status="RECOVERY",
                                is_paused=is_paused
                            )
                            live.update(dashboard.get_renderable())
                            last_update_time = current_time
                        time.sleep(0.1)

            # --- PHASE 3: COOLDOWN (PNS) ---
            voice.speak("Workout complete. Beginning Decompression.")
            voice.speak("Cooldown phase. Begin decompression.")
            
            # Small delay to let the completion message play before starting cooldown
            time.sleep(1.0)
            
            for ex in cooldown:
                voice.speak(f"Transition to {ex['name']}")
                voice.speak(f"{ex['name']}: {ex['why']}")
                voice.speak("Recovery is when the magic happens. Embrace it.")
                
                duration = 45 # Longer for stretches
                start_time = time.time()
                total_pause_time = 0
                last_update_time = 0
                recovery_cues_given = False
                
                while time.time() - start_time - total_pause_time < duration:
                    # Check for pause (during cooldown, just track but don't announce)
                    is_paused = keyboard_handler.get_pause_state()
                    if is_paused:
                        # During cooldown, track pause time but don't announce pause messages
                        # to avoid interrupting the decompression flow
                        pause_start = time.time()
                        while keyboard_handler.get_pause_state():
                            time.sleep(0.1)
                        pause_duration = time.time() - pause_start
                        total_pause_time += pause_duration
                    
                    elapsed = time.time() - start_time - total_pause_time
                    remaining = int(duration - elapsed)
                    current_time = time.time()
                    
                    # Give recovery cues during cooldown
                    if not recovery_cues_given and elapsed > 15:
                        voice.speak("Breathe deeply. Let your body recover.")
                        voice.speak("Stay hydrated. Water is performance.")
                        recovery_cues_given = True
                    
                    # Only update dashboard every 0.2 seconds to reduce lag
                    if current_time - last_update_time >= 0.2:
                        dashboard.update(
                            focus=plan['focus'],
                            readiness=readiness,
                            current_ex=ex['name'],
                            next_ex="Cooldown Sequence",
                            note=ex['why'],
                            guide=ex.get('guide', ''),
                            time_left=remaining,
                            total_time=duration,
                            status="COOLDOWN",
                            is_paused=is_paused
                        )
                        live.update(dashboard.get_renderable())
                        last_update_time = current_time
                    time.sleep(0.1)

        # Success
        voice.speak("Session terminated. Well done.")
        voice.speak("Session complete. Excellent work.")
        log_entry["status"] = "Complete"
        
        # Validated Input for RPE
        rpe = input_handler.prompt_int("Rate Difficulty (1-10): ", 1, 10)
        log_entry["rpe"] = rpe
        
        db.save_workout(log_entry)
        print("Data Saved.")

    except KeyboardInterrupt:
        print("\n\nSystem Aborted. Saving partial progress...")
        log_entry["status"] = "Aborted"
        db.save_workout(log_entry)
        
    finally:
        keyboard_handler.stop()
        voice.shutdown()

if __name__ == "__main__":
    run_system()
