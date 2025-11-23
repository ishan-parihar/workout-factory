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
    """
    was_paused = False
    pause_start = None
    total_pause_time = 0
    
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
            for ex in warmup:
                voice.speak(f"Perform {ex['name']}")
                
                # Fixed duration for warmup moves
                duration = 30 
                start_time = time.time()
                total_pause_time = 0
                last_update_time = 0
                
                while time.time() - start_time - total_pause_time < duration:
                    # Check for pause
                    is_paused = keyboard_handler.get_pause_state()
                    if is_paused:
                        pause_duration = pause_aware_sleep(keyboard_handler, voice)
                        total_pause_time += pause_duration
                    
                    elapsed = time.time() - start_time - total_pause_time
                    remaining = int(duration - elapsed)
                    current_time = time.time()
                    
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
            for r in range(1, cfg['rounds'] + 1):
                voice.speak(f"Round {r}")
                
                for i, ex in enumerate(exercises):
                    # Determine Next
                    if i < len(exercises) - 1:
                        next_ex = exercises[i+1]['name']
                    elif r < cfg['rounds']:
                        next_ex = f"Round {r+1} - {exercises[0]['name']}"
                    else:
                        next_ex = "Cooldown Phase"

                    # Countdown
                    voice.speak(f"Get ready for {ex['name']}. 3, 2, 1, Go.")
                    
                    # Work Timer Loop
                    duration = cfg['work']
                    start_time = time.time()
                    total_pause_time = 0
                    ten_second_warning_given = False
                    last_update_time = 0
                    
                    while time.time() - start_time - total_pause_time < duration:
                        # Check for pause
                        is_paused = keyboard_handler.get_pause_state()
                        if is_paused:
                            pause_duration = pause_aware_sleep(keyboard_handler, voice)
                            total_pause_time += pause_duration
                        
                        elapsed = time.time() - start_time - total_pause_time
                        remaining = int(duration - elapsed)
                        current_time = time.time()
                        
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
                            # Check for pause
                            is_paused = keyboard_handler.get_pause_state()
                            if is_paused:
                                pause_duration = pause_aware_sleep(keyboard_handler, voice)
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
                    rest_dur = cfg['rest']
                    start_rest = time.time()
                    total_pause_time = 0
                    last_update_time = 0
                    
                    while time.time() - start_rest - total_pause_time < rest_dur:
                        # Check for pause
                        is_paused = keyboard_handler.get_pause_state()
                        if is_paused:
                            pause_duration = pause_aware_sleep(keyboard_handler, voice)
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
            for ex in cooldown:
                voice.speak(f"Transition to {ex['name']}")
                
                duration = 45 # Longer for stretches
                start_time = time.time()
                total_pause_time = 0
                last_update_time = 0
                
                while time.time() - start_time - total_pause_time < duration:
                    # Check for pause
                    is_paused = keyboard_handler.get_pause_state()
                    if is_paused:
                        pause_duration = pause_aware_sleep(keyboard_handler, voice)
                        total_pause_time += pause_duration
                    
                    elapsed = time.time() - start_time - total_pause_time
                    remaining = int(duration - elapsed)
                    current_time = time.time()
                    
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
