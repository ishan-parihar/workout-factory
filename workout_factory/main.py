#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Suppress Pygame Support Prompt
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

import time
import sys
from datetime import datetime
from rich.live import Live
from rich.console import Console
from core.database import Database
from core.engine import WorkoutEngine
from modules.bio_state import BioSensor
from modules.neuro import CNSPrimer
from ui.hardware import Hardware
from ui.tui import Dashboard, InputHandler
from ui.voice import VoiceEngine
from modules.context import ContextManager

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
        
        # Connect Voice to Dashboard
        voice.set_caption_callback(dashboard.set_caption)
        time.sleep(1.5) 

    # 2. Input Phase (Questionary)
    input_handler.clear()
    input_handler.header("SYSTEM CALIBRATION")
    
    # Context Selection
    context = context_manager.get_context_from_user()
    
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
        with Live(dashboard.get_renderable(), refresh_per_second=10, screen=True) as live:
            # Intro
            voice.speak(f"Welcome to the Iron Temple. Today's focus is {plan['focus']}. Mode: {plan['intensity']}.")
            time.sleep(4) 

            # --- PHASE 1: WARMUP (RAMP) ---
            voice.speak("Phase 1: RAMP Warmup. Mobilize and Potentiate.")
            for ex in warmup:
                voice.speak(f"Perform {ex['name']}")
                
                # Fixed duration for warmup moves
                duration = 30 
                start_time = time.time()
                while time.time() - start_time < duration:
                    elapsed = time.time() - start_time
                    remaining = int(duration - elapsed)
                    
                    dashboard.update(
                        focus=plan['focus'],
                        readiness=readiness,
                        current_ex=ex['name'],
                        next_ex="Warmup Sequence",
                        note=ex['why'],
                        guide=ex.get('guide', ''),
                        time_left=remaining,
                        total_time=duration,
                        status="WARMUP"
                    )
                    live.update(dashboard.get_renderable())
                    time.sleep(0.1)
            
            voice.speak("Warmup complete. Prepare for the work.")
            time.sleep(2)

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
                    while time.time() - start_time < duration:
                        elapsed = time.time() - start_time
                        remaining = int(duration - elapsed)
                        
                        dashboard.update(
                            focus=plan['focus'],
                            readiness=readiness,
                            current_ex=ex['name'],
                            next_ex=next_ex,
                            note=ex['why'],
                            guide=ex.get('guide', ''),
                            time_left=remaining,
                            total_time=duration,
                            status=plan['intensity']
                        )
                        live.update(dashboard.get_renderable())
                        
                        # Voice cues
                        if remaining == 10 and int(elapsed * 10) % 10 == 0: 
                             voice.speak("Ten seconds")
                        
                        time.sleep(0.1)

                    # Rest Period
                    if i < len(exercises) - 1:
                        voice.speak("Rest")
                        
                        rest_dur = 15
                        start_rest = time.time()
                        while time.time() - start_rest < rest_dur:
                            elapsed = time.time() - start_rest
                            remaining = int(rest_dur - elapsed)
                            
                            dashboard.update(
                                focus=plan['focus'],
                                readiness=readiness,
                                current_ex="REST / TRANSITION",
                                next_ex=next_ex,
                                note="Breathe. Get Set.",
                                guide="",
                                time_left=remaining,
                                total_time=rest_dur,
                                status="REST"
                            )
                            live.update(dashboard.get_renderable())
                            time.sleep(0.1)
                
                # Round Rest
                if r < cfg['rounds']:
                    voice.speak("Round complete")
                    rest_dur = cfg['rest']
                    start_rest = time.time()
                    while time.time() - start_rest < rest_dur:
                        elapsed = time.time() - start_rest
                        remaining = int(rest_dur - elapsed)
                        
                        dashboard.update(
                            focus=plan['focus'],
                            readiness=readiness,
                            current_ex="ROUND RECOVERY",
                            next_ex=f"Round {r+1}",
                            note="Hydrate. Shake out tension.",
                            guide="",
                            time_left=remaining,
                            total_time=rest_dur,
                            status="RECOVERY"
                        )
                        live.update(dashboard.get_renderable())
                        time.sleep(0.1)

            # --- PHASE 3: COOLDOWN (PNS) ---
            voice.speak("Workout complete. Beginning Decompression.")
            for ex in cooldown:
                voice.speak(f"Transition to {ex['name']}")
                
                duration = 45 # Longer for stretches
                start_time = time.time()
                while time.time() - start_time < duration:
                    elapsed = time.time() - start_time
                    remaining = int(duration - elapsed)
                    
                    dashboard.update(
                        focus=plan['focus'],
                        readiness=readiness,
                        current_ex=ex['name'],
                        next_ex="Cooldown Sequence",
                        note=ex['why'],
                        guide=ex.get('guide', ''),
                        time_left=remaining,
                        total_time=duration,
                        status="COOLDOWN"
                    )
                    live.update(dashboard.get_renderable())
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
        voice.shutdown()

if __name__ == "__main__":
    run_system()
