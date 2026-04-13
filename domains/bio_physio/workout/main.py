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

class WorkoutTimer:
    """Centralized timer system for consistent progress tracking."""
    
    def __init__(self, total_duration, start_time=None):
        self.total_duration = total_duration
        self.start_time = start_time or time.time()
        self.pause_start = None
        self.total_pause_time = 0
        self.last_update_time = 0
        self.update_interval = 0.1  # 100ms for smooth updates
        
    def get_elapsed(self):
        """Get elapsed time excluding pauses."""
        current_time = time.time()
        return current_time - self.start_time - self.total_pause_time
    
    def get_remaining(self):
        """Get remaining time."""
        elapsed = self.get_elapsed()
        return max(0, int(self.total_duration - elapsed))
    
    def get_progress_percentage(self):
        """Get progress as percentage."""
        elapsed = self.get_elapsed()
        return min(100, (elapsed / self.total_duration) * 100)
    
    def is_time_up(self):
        """Check if timer has completed."""
        return self.get_elapsed() >= self.total_duration
    
    def should_update_ui(self):
        """Check if it's time to update the UI (throttled)."""
        current_time = time.time()
        if current_time - self.last_update_time >= self.update_interval:
            self.last_update_time = current_time
            return True
        return False
    
    def handle_pause_start(self):
        """Call when pause begins."""
        if self.pause_start is None:
            self.pause_start = time.time()
    
    def handle_pause_end(self):
        """Call when pause ends, returns pause duration."""
        if self.pause_start is not None:
            pause_duration = time.time() - self.pause_start
            self.total_pause_time += pause_duration
            self.pause_start = None
            return pause_duration
        return 0

from domains.bio_physio.workout.internal.database import Database
from domains.bio_physio.workout.internal.engine import WorkoutEngine
from domains.bio_physio.workout.modules.bio_state import BioSensor
from domains.bio_physio.workout.modules.neuro import CNSPrimer
from domains.bio_physio.workout.ui.hardware import Hardware
from domains.bio_physio.workout.ui.tui import Dashboard, InputHandler
from domains.bio_physio.workout.ui.voice import VoiceEngine
from domains.bio_physio.workout.ui.keyboard_input import KeyboardInputHandler
from domains.bio_physio.workout.modules.context import ContextManager
from domains.bio_physio.workout.modules.workout_state import WorkoutStateManager, WorkoutState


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
            voice.wait_for_queue(timeout=10)  # Wait for pause announcement to complete
            was_paused = True
            pause_start = time.time()
        time.sleep(check_interval)
    
    if was_paused:
        total_pause_time = time.time() - pause_start
        voice.speak("Resuming")
        voice.wait_for_queue(timeout=10)  # Wait for resume announcement to complete
        
    time.sleep(check_interval)
    return total_pause_time

def run_system_with_resume(saved_state, hardware, db, voice, dashboard, keyboard_handler, state_manager, console):
    """
    Resume a workout from a saved checkpoint.
    Skips completed phases and resumes from the interrupted position.
    """
    # Restore plan from saved state
    plan = {
        'focus': saved_state.focus,
        'context': saved_state.context,
        'intensity': saved_state.intensity,
        'config': saved_state.config,
        'exercises': saved_state.exercises,
        'warmup': saved_state.warmup,
        'cooldown': saved_state.cooldown,
        'calibration': saved_state.calibration
    }
    
    cfg = plan['config']
    exercises = plan['exercises']
    warmup = plan['warmup']
    cooldown = plan['cooldown']
    bio_data = saved_state.bio_data
    readiness = saved_state.readiness
    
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
    
    # Start keyboard listener
    console.print("[dim]Press [bold]SPACEBAR[/] to pause/resume workout[/]\n")
    keyboard_handler.start()
    
    try:
        with Live(dashboard.get_renderable(), refresh_per_second=5, screen=True, redirect_stderr=False) as live:
            # Intro
            voice.speak("Resuming from checkpoint.")
            voice.pause(0.5)
            voice.speak(f"Focus: {plan['focus']}. Mode: {plan['intensity']}.")
            voice.pause(1.0)
            voice.wait_for_queue(timeout=30)  # Wait for resume intro to complete
            
            # Determine what phase to resume from
            if saved_state.phase == "warmup":
                voice.speak("Continuing warmup sequence.")
                voice.pause(1.0)
                voice.wait_for_queue(timeout=30)  # Wait for warmup continuation announcement
                
                # Resume warmup from interrupted exercise
                for ex_idx in range(saved_state.exercise_idx, len(warmup)):
                    ex = warmup[ex_idx]
                    
                    # Save checkpoint
                    current_state = WorkoutState(
                        phase="warmup",
                        round_num=0,
                        exercise_idx=ex_idx,
                        elapsed_time=0,
                        focus=plan['focus'],
                        context=plan['context'],
                        intensity=plan['intensity'],
                        config=cfg,
                        exercises=exercises,
                        warmup=warmup,
                        cooldown=cooldown,
                        bio_data=bio_data,
                        readiness=readiness,
                        timestamp="",
                        calibration=plan['calibration']
                    )
                    state_manager.save_checkpoint(current_state)
                    
                    voice.speak(f"Perform {ex['name']}")
                    voice.pause(0.5)
                    voice.wait_for_queue(timeout=30)  # Wait for warmup exercise announcement
                    
                    duration = 30
                    timer = WorkoutTimer(duration)
                    
                    while not timer.is_time_up():
                        is_paused = keyboard_handler.get_pause_state()
                        if is_paused:
                            timer.handle_pause_start()
                            while keyboard_handler.get_pause_state():
                                time.sleep(0.05)
                            timer.handle_pause_end()
                        
                        if timer.should_update_ui():
                            dashboard.update(
                                focus=plan['focus'],
                                readiness=readiness,
                                current_ex=ex['name'],
                                next_ex="Warmup Sequence",
                                note=ex['why'],
                                guide=ex.get('guide', ''),
                                time_left=timer.get_remaining(),
                                total_time=duration,
                                status="WARMUP",
                                is_paused=keyboard_handler.get_pause_state()
                            )
                            live.update(dashboard.get_renderable())
                        
                        time.sleep(0.05)
                
                voice.speak("Warmup complete.")
                voice.pause(0.5)
                voice.wait_for_queue(timeout=30)  # Wait for warmup completion
                
                # After completing warmup, continue to work phase
                saved_state.phase = "work"
                saved_state.round_num = 1
                saved_state.exercise_idx = 0
            
            if saved_state.phase == "work":
                voice.speak("Continuing work phase.")
                voice.pause(1.0)
                voice.wait_for_queue(timeout=30)  # Wait for work phase continuation
                
                # Resume work from interrupted round and exercise
                for r in range(saved_state.round_num, cfg['rounds'] + 1):
                    voice.speak(f"Round {r}")
                    voice.pause(0.5)
                    voice.wait_for_queue(timeout=30)  # Wait for round announcement
                    
                    # Determine starting exercise index
                    start_ex_idx = saved_state.exercise_idx if r == saved_state.round_num else 0
                    
                    for i in range(start_ex_idx, len(exercises)):
                        ex = exercises[i]
                        
                        # Save checkpoint
                        current_state = WorkoutState(
                            phase="work",
                            round_num=r,
                            exercise_idx=i,
                            elapsed_time=0,
                            focus=plan['focus'],
                            context=plan['context'],
                            intensity=plan['intensity'],
                            config=cfg,
                            exercises=exercises,
                            warmup=warmup,
                            cooldown=cooldown,
                            bio_data=bio_data,
                            readiness=readiness,
                            timestamp="",
                            calibration=plan['calibration']
                        )
                        state_manager.save_checkpoint(current_state)
                        
                        # Determine Next
                        if i < len(exercises) - 1:
                            next_ex = exercises[i+1]['name']
                        elif r < cfg['rounds']:
                            next_ex = f"Round {r+1} - {exercises[0]['name']}"
                        else:
                            next_ex = "Cooldown Phase"
                        
                        voice.speak(f"Get ready for {ex['name']}.")
                        voice.pause(0.5)
                        voice.speak("3")
                        voice.pause(0.2)
                        voice.speak("2")
                        voice.pause(0.2)
                        voice.speak("1")
                        voice.pause(0.2)
                        voice.speak("Go.")
                        voice.wait_for_queue(timeout=30)  # Wait for countdown to complete before starting timer
                        
                        # Work Timer
                        duration = cfg['work']
                        timer = WorkoutTimer(duration)
                        
                        while not timer.is_time_up():
                            pause_duration = pause_aware_sleep(keyboard_handler, voice)
                            if pause_duration > 0:
                                timer.total_pause_time += pause_duration
                            
                            if timer.should_update_ui():
                                dashboard.update(
                                    focus=plan['focus'],
                                    readiness=readiness,
                                    current_ex=ex['name'],
                                    next_ex=next_ex,
                                    note=ex['why'],
                                    guide=ex.get('guide', ''),
                                    time_left=timer.get_remaining(),
                                    total_time=duration,
                                    status=plan['intensity'],
                                    is_paused=keyboard_handler.get_pause_state()
                                )
                                live.update(dashboard.get_renderable())
                            
                            time.sleep(0.05)
                        
                        # Rest between exercises
                        if i < len(exercises) - 1:
                            voice.speak("Rest")
                            voice.wait_for_queue(timeout=10)  # Wait for rest announcement
                            rest_dur = 15
                            timer = WorkoutTimer(rest_dur)
                            
                            while not timer.is_time_up():
                                pause_duration = pause_aware_sleep(keyboard_handler, voice)
                                if pause_duration > 0:
                                    timer.total_pause_time += pause_duration
                                
                                if timer.should_update_ui():
                                    dashboard.update(
                                        focus=plan['focus'],
                                        readiness=readiness,
                                        current_ex="REST / TRANSITION",
                                        next_ex=next_ex,
                                        note="Breathe. Get Set.",
                                        guide="",
                                        time_left=timer.get_remaining(),
                                        total_time=rest_dur,
                                        status="REST",
                                        is_paused=keyboard_handler.get_pause_state()
                                    )
                                    live.update(dashboard.get_renderable())
                                
                                time.sleep(0.05)
                    
                    # Round rest
                    if r < cfg['rounds']:
                        voice.speak("Round complete")
                        voice.pause(0.5)
                        voice.wait_for_queue(timeout=30)  # Wait for round complete announcement
                        
                        rest_dur = cfg['rest']
                        timer = WorkoutTimer(rest_dur)
                        
                        while not timer.is_time_up():
                            pause_duration = pause_aware_sleep(keyboard_handler, voice)
                            if pause_duration > 0:
                                timer.total_pause_time += pause_duration
                            
                            if timer.should_update_ui():
                                dashboard.update(
                                    focus=plan['focus'],
                                    readiness=readiness,
                                    current_ex="ROUND RECOVERY",
                                    next_ex=f"Round {r+1}",
                                    note="Hydrate. Shake out tension.",
                                    guide="",
                                    time_left=timer.get_remaining(),
                                    total_time=rest_dur,
                                    status="RECOVERY",
                                    is_paused=keyboard_handler.get_pause_state()
                                )
                                live.update(dashboard.get_renderable())
                            
                            time.sleep(0.05)
                
                voice.speak("Work phase complete.")
                voice.pause(0.5)
                voice.wait_for_queue(timeout=30)  # Wait for work phase completion
                
                # After work, continue to cooldown
                saved_state.phase = "cooldown"
                saved_state.exercise_idx = 0
            
            if saved_state.phase == "cooldown":
                voice.speak("Beginning cooldown.")
                voice.pause(1.0)
                voice.wait_for_queue(timeout=30)  # Wait for cooldown intro
                
                # Resume cooldown from interrupted exercise
                for ex_idx in range(saved_state.exercise_idx, len(cooldown)):
                    ex = cooldown[ex_idx]
                    
                    # Save checkpoint
                    current_state = WorkoutState(
                        phase="cooldown",
                        round_num=0,
                        exercise_idx=ex_idx,
                        elapsed_time=0,
                        focus=plan['focus'],
                        context=plan['context'],
                        intensity=plan['intensity'],
                        config=cfg,
                        exercises=exercises,
                        warmup=warmup,
                        cooldown=cooldown,
                        bio_data=bio_data,
                        readiness=readiness,
                        timestamp="",
                        calibration=plan['calibration']
                    )
                    state_manager.save_checkpoint(current_state)
                    
                    voice.speak(f"Transition to {ex['name']}")
                    voice.pause(0.5)
                    voice.wait_for_queue(timeout=30)  # Wait for cooldown exercise announcement
                    
                    duration = 45
                    timer = WorkoutTimer(duration)
                    
                    while not timer.is_time_up():
                        is_paused = keyboard_handler.get_pause_state()
                        if is_paused:
                            timer.handle_pause_start()
                            while keyboard_handler.get_pause_state():
                                time.sleep(0.05)
                            timer.handle_pause_end()
                        
                        if timer.should_update_ui():
                            dashboard.update(
                                focus=plan['focus'],
                                readiness=readiness,
                                current_ex=ex['name'],
                                next_ex="Cooldown Sequence",
                                note=ex['why'],
                                guide=ex.get('guide', ''),
                                time_left=timer.get_remaining(),
                                total_time=duration,
                                status="COOLDOWN",
                                is_paused=keyboard_handler.get_pause_state()
                            )
                            live.update(dashboard.get_renderable())
                        
                        time.sleep(0.05)
            
            # Success
            voice.speak("Session terminated.")
            voice.pause(0.5)
            voice.speak("Well done.")
            voice.wait_for_queue(timeout=30)  # Wait for final message to complete
            log_entry["status"] = "Complete"
            
            # Clear checkpoint on successful completion
            state_manager.clear_checkpoint()
            
            # Validated Input for RPE
            input_handler = InputHandler()
            rpe = input_handler.prompt_int("Rate Difficulty (1-10): ", 1, 10)
            log_entry["rpe"] = rpe
            
            db.save_workout(log_entry)
            print("Data Saved.")
    
    except KeyboardInterrupt:
        print("\n\nWorkout interrupted. Progress saved.")
        print("Run the program again to resume from where you left off.")
        log_entry["status"] = "Incomplete"
        db.save_workout(log_entry)
    
    finally:
        keyboard_handler.stop()
        voice.shutdown()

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
        
        # Initialize State Manager
        state_manager = WorkoutStateManager()

    # Check for incomplete workout / resume functionality
    if state_manager.has_checkpoint():
        input_handler.clear()
        input_handler.header("RESUME WORKOUT")
        
        # Show workout summary
        summary = state_manager.get_checkpoint_summary()
        if summary:
            console.print(f"\\n[bold yellow]📍 {summary}[/bold yellow]\\n")
        
        # Prompt user to resume
        resume_choice = input_handler.prompt_list(
            "Do you want to resume from where you left off?",
            ["Yes - Resume Workout", "No - Start Fresh Workout"]
        )
        
        if resume_choice == "Yes - Resume Workout":
            saved_state = state_manager.load_checkpoint()
            if saved_state:
                console.print("[bold green]Resuming workout...[/bold green]")
                time.sleep(1)
                return run_system_with_resume(
                    saved_state, 
                    hardware, 
                    db, 
                    voice, 
                    dashboard,
                    keyboard_handler,
                    state_manager,
                    console
                )
        else:
            # User chose to start fresh, clear old checkpoint
            state_manager.clear_checkpoint()
            console.print("[dim]Starting fresh workout...[/dim]")
            time.sleep(1)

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
            voice.speak(f"Welcome to the Iron Temple.")
            voice.pause(0.5)
            voice.speak(f"Today's focus is {plan['focus']}.")
            voice.pause(0.3)
            voice.speak(f"Mode: {plan['intensity']}.")
            voice.pause(1.0)
            voice.wait_for_queue(timeout=30)  # Wait for intro to complete

            # --- PHASE 1: WARMUP (RAMP) ---
            voice.speak("Phase 1: RAMP Warmup.")
            voice.pause(0.3)
            voice.speak("Mobilize and Potentiate.")
            voice.pause(0.5)
            voice.speak("Warmup sequence initiated.")
            voice.pause(1.0)
            voice.wait_for_queue(timeout=30)  # Wait for warmup intro to complete
            
            # Reset pause state to ensure clean warmup start
            keyboard_handler.reset_pause()
            
            for ex_idx, ex in enumerate(warmup):
                # Save checkpoint before starting this exercise
                current_state = WorkoutState(
                    phase="warmup",
                    round_num=0,
                    exercise_idx=ex_idx,
                    elapsed_time=0,
                    focus=plan['focus'],
                    context=plan['context'],
                    intensity=plan['intensity'],
                    config=cfg,
                    exercises=exercises,
                    warmup=warmup,
                    cooldown=cooldown,
                    bio_data=bio_data,
                    readiness=readiness,
                    timestamp="",  # Will be set by state_manager
                    calibration=plan['calibration']
                )
                state_manager.save_checkpoint(current_state)
                
                # Enhanced warmup announcement with explanation
                voice.speak(f"Perform {ex['name']}")
                voice.pause(0.5)
                voice.speak(f"{ex['name']}: {ex['why']}")
                voice.pause(0.5)
                voice.speak("Focus on form over speed. Quality beats quantity.")
                voice.pause(1.0)
                voice.wait_for_queue(timeout=30)  # Wait for warmup exercise intro to complete
                
                # Fixed duration for warmup moves - use improved timer system
                duration = 30
                timer = WorkoutTimer(duration)
                coach_cues_given = False
                
                while not timer.is_time_up():
                    # Handle pause state with improved logic
                    is_paused = keyboard_handler.get_pause_state()
                    if is_paused:
                        timer.handle_pause_start()
                        # During warmup, just track time but don't announce pause messages
                        while keyboard_handler.get_pause_state():
                            time.sleep(0.05)  # Smaller sleep for responsive pause
                        timer.handle_pause_end()
                    
                    # Give coach cues during warmup
                    elapsed = timer.get_elapsed()
                    if not coach_cues_given and elapsed > 10:
                        voice.speak("Breathe steadily.")
                        voice.pause(0.3)
                        voice.speak("In on effort, out on release.")
                        coach_cues_given = True
                    
                    # Update dashboard with optimized timing
                    if timer.should_update_ui():
                        dashboard.update(
                            focus=plan['focus'],
                            readiness=readiness,
                            current_ex=ex['name'],
                            next_ex="Warmup Sequence",
                            note=ex['why'],
                            guide=ex.get('guide', ''),
                            time_left=timer.get_remaining(),
                            total_time=duration,
                            status="WARMUP",
                            is_paused=keyboard_handler.get_pause_state()
                        )
                        live.update(dashboard.get_renderable())
                    
                    time.sleep(0.05)  # Smaller sleep for smoother updates
            
            voice.speak("Warmup complete.")
            voice.pause(0.5)
            voice.speak("Prepare for the work.")
            voice.pause(1.0)
            voice.wait_for_queue(timeout=30)  # Wait for warmup completion announcements

            # --- PHASE 2: THE WORK ---
            voice.speak("Work phase begins.")
            voice.pause(0.3)
            voice.speak("Engage full intensity.")
            voice.pause(1.0)
            voice.wait_for_queue(timeout=30)  # Wait for work phase intro to complete
            
            for r in range(1, cfg['rounds'] + 1):
                voice.speak(f"Round {r}")
                voice.pause(0.5)
                voice.speak("Push your limits today.")
                voice.pause(1.0)
                voice.wait_for_queue(timeout=30)  # Wait for round intro to complete
                
                for i, ex in enumerate(exercises):
                    # Save checkpoint before starting this exercise
                    current_state = WorkoutState(
                        phase="work",
                        round_num=r,
                        exercise_idx=i,
                        elapsed_time=0,
                        focus=plan['focus'],
                        context=plan['context'],
                        intensity=plan['intensity'],
                        config=cfg,
                        exercises=exercises,
                        warmup=warmup,
                        cooldown=cooldown,
                        bio_data=bio_data,
                        readiness=readiness,
                        timestamp="",  # Will be set by state_manager
                        calibration=plan['calibration']
                    )
                    state_manager.save_checkpoint(current_state)
                    
                    # Determine Next
                    if i < len(exercises) - 1:
                        next_ex = exercises[i+1]['name']
                    elif r < cfg['rounds']:
                        next_ex = f"Round {r+1} - {exercises[0]['name']}"
                    else:
                        next_ex = "Cooldown Phase"

                    # Countdown with comprehensive trainer coaching
                    voice.speak(f"Get ready for {ex['name']}.")
                    voice.pause(0.5)
                    voice.speak("3")
                    voice.pause(0.2)
                    voice.speak("2")
                    voice.pause(0.2)
                    voice.speak("1")
                    voice.pause(0.2)
                    voice.speak("Go.")
                    voice.wait_for_queue(timeout=30)  # Wait for countdown to complete before starting timer
                    
                    # Work Timer Loop - improved with centralized timing
                    duration = cfg['work']
                    timer = WorkoutTimer(duration)
                    ten_second_warning_given = False
                    mid_work_coaching_given = False
                    
                    while not timer.is_time_up():
                        # Handle pause with improved pause-aware sleep
                        pause_duration = pause_aware_sleep(keyboard_handler, voice)
                        if pause_duration > 0:
                            timer.total_pause_time += pause_duration
                        
                        elapsed = timer.get_elapsed()
                        remaining = timer.get_remaining()
                        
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
                        
                        # Update dashboard with optimized timing
                        if timer.should_update_ui():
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
                                is_paused=keyboard_handler.get_pause_state()
                            )
                            live.update(dashboard.get_renderable())
                        
                        # Voice cues (only announce once when reaching 10 seconds)
                        if remaining == 10 and not ten_second_warning_given:
                             voice.speak("Ten seconds")
                             voice.pause(0.5)
                             voice.speak("Strong finish.")
                             voice.pause(0.3)
                             voice.speak("You're almost there.")
                             ten_second_warning_given = True
                        
                        time.sleep(0.05)  # Smaller sleep for smoother updates

                    # Rest Period - improved with centralized timing
                    if i < len(exercises) - 1:
                        voice.speak("Rest")
                        voice.wait_for_queue(timeout=10)  # Wait for rest announcement
                        
                        rest_dur = 15
                        timer = WorkoutTimer(rest_dur)
                        
                        while not timer.is_time_up():
                            # Check for pause using pause_aware_sleep (handles both detection and announcement)
                            pause_duration = pause_aware_sleep(keyboard_handler, voice)
                            if pause_duration > 0:
                                timer.total_pause_time += pause_duration
                            
                            # Update dashboard with optimized timing
                            if timer.should_update_ui():
                                dashboard.update(
                                    focus=plan['focus'],
                                    readiness=readiness,
                                    current_ex="REST / TRANSITION",
                                    next_ex=next_ex,
                                    note="Breathe. Get Set.",
                                    guide="",
                                    time_left=timer.get_remaining(),
                                    total_time=rest_dur,
                                    status="REST",
                                    is_paused=keyboard_handler.get_pause_state()
                                )
                                live.update(dashboard.get_renderable())
                            
                            time.sleep(0.05)  # Smaller sleep for smoother updates
                
                # Round Rest - improved with centralized timing
                if r < cfg['rounds']:
                    voice.speak("Round complete")
                    voice.pause(0.5)
                    voice.speak("Recovery phase.")
                    voice.pause(0.3)
                    voice.speak("Active rest mode.")
                    voice.wait_for_queue(timeout=30)  # Wait for round complete announcements
                    
                    rest_dur = cfg['rest']
                    timer = WorkoutTimer(rest_dur)
                    
                    while not timer.is_time_up():
                        # Check for pause using pause_aware_sleep (handles both detection and announcement)
                        pause_duration = pause_aware_sleep(keyboard_handler, voice)
                        if pause_duration > 0:
                            timer.total_pause_time += pause_duration
                        
                        # Update dashboard with optimized timing
                        if timer.should_update_ui():
                            dashboard.update(
                                focus=plan['focus'],
                                readiness=readiness,
                                current_ex="ROUND RECOVERY",
                                next_ex=f"Round {r+1}",
                                note="Hydrate. Shake out tension.",
                                guide="",
                                time_left=timer.get_remaining(),
                                total_time=rest_dur,
                                status="RECOVERY",
                                is_paused=keyboard_handler.get_pause_state()
                            )
                            live.update(dashboard.get_renderable())
                        
                        time.sleep(0.05)  # Smaller sleep for smoother updates

            # --- PHASE 3: COOLDOWN (PNS) ---
            voice.speak("Workout complete.")
            voice.pause(0.5)
            voice.speak("Beginning Decompression.")
            voice.pause(1.0)
            voice.wait_for_queue(timeout=30)  # Wait for workout completion announcement
            
            for ex_idx, ex in enumerate(cooldown):
                # Save checkpoint before starting this exercise
                current_state = WorkoutState(
                    phase="cooldown",
                    round_num=0,
                    exercise_idx=ex_idx,
                    elapsed_time=0,
                    focus=plan['focus'],
                    context=plan['context'],
                    intensity=plan['intensity'],
                    config=cfg,
                    exercises=exercises,
                    warmup=warmup,
                    cooldown=cooldown,
                    bio_data=bio_data,
                    readiness=readiness,
                    timestamp="",  # Will be set by state_manager
                    calibration=plan['calibration']
                )
                state_manager.save_checkpoint(current_state)
                
                voice.speak(f"Transition to {ex['name']}")
                voice.pause(0.5)
                voice.speak(f"{ex['name']}: {ex['why']}")
                voice.pause(0.5)
                voice.speak("Recovery is when the magic happens. Embrace it.")
                voice.pause(1.0)
                voice.wait_for_queue(timeout=30)  # Wait for cooldown exercise intro to complete
                
                duration = 45 # Longer for stretches
                timer = WorkoutTimer(duration)
                recovery_cues_given = False
                
                while not timer.is_time_up():
                    # Handle pause (during cooldown, just track but don't announce)
                    is_paused = keyboard_handler.get_pause_state()
                    if is_paused:
                        # During cooldown, track pause time but don't announce pause messages
                        # to avoid interrupting the decompression flow
                        timer.handle_pause_start()
                        while keyboard_handler.get_pause_state():
                            time.sleep(0.05)  # Smaller sleep for responsive pause
                        timer.handle_pause_end()
                    
                    elapsed = timer.get_elapsed()
                    
                    # Give recovery cues during cooldown
                    if not recovery_cues_given and elapsed > 15:
                        voice.speak("Breathe deeply.")
                        voice.pause(0.5)
                        voice.speak("Let your body recover.")
                        recovery_cues_given = True
                    
                    # Update dashboard with optimized timing
                    if timer.should_update_ui():
                        dashboard.update(
                            focus=plan['focus'],
                            readiness=readiness,
                            current_ex=ex['name'],
                            next_ex="Cooldown Sequence",
                            note=ex['why'],
                            guide=ex.get('guide', ''),
                            time_left=timer.get_remaining(),
                            total_time=duration,
                            status="COOLDOWN",
                            is_paused=keyboard_handler.get_pause_state()
                        )
                        live.update(dashboard.get_renderable())
                    
                    time.sleep(0.05)  # Smaller sleep for smoother updates

        # Success
        voice.speak("Session terminated.")
        voice.pause(0.5)
        voice.speak("Well done.")
        voice.wait_for_queue(timeout=30)  # Wait for final message to complete
        log_entry["status"] = "Complete"
        
        # Clear checkpoint on successful completion
        state_manager.clear_checkpoint()
        
        # Validated Input for RPE
        rpe = input_handler.prompt_int("Rate Difficulty (1-10): ", 1, 10)
        log_entry["rpe"] = rpe
        
        db.save_workout(log_entry)
        print("Data Saved.")

    except KeyboardInterrupt:
        print("\n\nWorkout interrupted. Progress saved.")
        print("Run the program again to resume from where you left off.")
        log_entry["status"] = "Incomplete"
        db.save_workout(log_entry)
        # Note: checkpoint is already saved at each exercise, so user can resume
        
    finally:
        keyboard_handler.stop()
        voice.shutdown()

if __name__ == "__main__":
    run_system()
