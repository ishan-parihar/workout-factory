#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Workout State Manager - Handles checkpoint persistence and resume functionality.

This module provides the ability to save workout progress and resume from
where the user left off if the workout was interrupted.
"""

import json
import os
import time
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any
from pathlib import Path


# Checkpoint file location
DATA_DIR = "data"
CHECKPOINT_FILE = os.path.join(DATA_DIR, "workout_checkpoint.json")
CHECKPOINT_TIMEOUT_HOURS = 24  # Discard checkpoints older than 24 hours


@dataclass
class WorkoutState:
    """Represents the current state of a workout session."""
    
    # Execution position
    phase: str  # "warmup", "work", "cooldown"
    round_num: int  # Current round (1-indexed, 0 for warmup/cooldown)
    exercise_idx: int  # Current exercise index in the phase
    elapsed_time: float  # Time elapsed in current exercise
    
    # Workout plan
    focus: str
    context: str
    intensity: str
    config: Dict[str, int]  # rounds, work, rest
    exercises: List[Dict[str, str]]
    warmup: List[Dict[str, str]]
    cooldown: List[Dict[str, str]]
    
    # Bio data
    bio_data: Dict[str, Any]
    readiness: float
    
    # Metadata
    timestamp: str  # When checkpoint was saved
    calibration: str
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'WorkoutState':
        """Create WorkoutState from dictionary."""
        return cls(**data)


class WorkoutStateManager:
    """Manages workout checkpoint persistence and restoration."""
    
    def __init__(self, checkpoint_file: str = CHECKPOINT_FILE):
        self.checkpoint_file = checkpoint_file
        self._ensure_data_dir()
    
    def _ensure_data_dir(self):
        """Ensure the data directory exists."""
        os.makedirs(DATA_DIR, exist_ok=True)
    
    def has_checkpoint(self) -> bool:
        """
        Check if a valid checkpoint exists.
        Returns False if checkpoint is too old (>24 hours).
        """
        if not os.path.exists(self.checkpoint_file):
            return False
        
        try:
            state = self.load_checkpoint()
            if state is None:
                return False
            
            # Check if checkpoint is too old
            checkpoint_time = datetime.fromisoformat(state.timestamp)
            age = datetime.now() - checkpoint_time
            
            if age > timedelta(hours=CHECKPOINT_TIMEOUT_HOURS):
                # Checkpoint is stale, remove it
                self.clear_checkpoint()
                return False
            
            return True
        except Exception:
            return False
    
    def save_checkpoint(self, state: WorkoutState) -> bool:
        """
        Save workout checkpoint to disk.
        Uses atomic write (temp file + rename) to prevent corruption.
        """
        try:
            # Update timestamp
            state.timestamp = datetime.now().isoformat()
            
            # Write to temporary file first
            temp_file = f"{self.checkpoint_file}.tmp"
            with open(temp_file, 'w') as f:
                json.dump(state.to_dict(), f, indent=2)
            
            # Atomic rename
            os.replace(temp_file, self.checkpoint_file)
            return True
            
        except Exception as e:
            print(f"Failed to save checkpoint: {e}")
            return False
    
    def load_checkpoint(self) -> Optional[WorkoutState]:
        """
        Load workout checkpoint from disk.
        Returns None if checkpoint doesn't exist or is corrupted.
        """
        if not os.path.exists(self.checkpoint_file):
            return None
        
        try:
            with open(self.checkpoint_file, 'r') as f:
                data = json.load(f)
            
            # Validate required fields
            required_fields = [
                'phase', 'round_num', 'exercise_idx', 'elapsed_time',
                'focus', 'intensity', 'config', 'exercises', 'warmup',
                'cooldown', 'bio_data', 'readiness', 'timestamp'
            ]
            
            for field in required_fields:
                if field not in data:
                    print(f"Corrupted checkpoint: missing field '{field}'")
                    return None
            
            return WorkoutState.from_dict(data)
            
        except (json.JSONDecodeError, TypeError, ValueError) as e:
            print(f"Failed to load checkpoint: {e}")
            return None
    
    def clear_checkpoint(self) -> bool:
        """
        Remove checkpoint file.
        Called when workout completes successfully.
        """
        try:
            if os.path.exists(self.checkpoint_file):
                os.remove(self.checkpoint_file)
            return True
        except Exception as e:
            print(f"Failed to clear checkpoint: {e}")
            return False
    
    def get_checkpoint_age(self) -> Optional[timedelta]:
        """
        Get the age of the current checkpoint.
        Returns None if no checkpoint exists.
        """
        state = self.load_checkpoint()
        if state is None:
            return None
        
        try:
            checkpoint_time = datetime.fromisoformat(state.timestamp)
            return datetime.now() - checkpoint_time
        except Exception:
            return None
    
    def get_checkpoint_summary(self) -> Optional[str]:
        """
        Get a human-readable summary of the checkpoint.
        Example: "PUSH workout interrupted at Round 2, Exercise 3 (2 minutes ago)"
        """
        state = self.load_checkpoint()
        if state is None:
            return None
        
        age = self.get_checkpoint_age()
        if age is None:
            age_str = "unknown time ago"
        elif age.total_seconds() < 60:
            age_str = "just now"
        elif age.total_seconds() < 3600:
            minutes = int(age.total_seconds() / 60)
            age_str = f"{minutes} minute{'s' if minutes != 1 else ''} ago"
        else:
            hours = int(age.total_seconds() / 3600)
            age_str = f"{hours} hour{'s' if hours != 1 else ''} ago"
        
        # Build summary based on phase
        if state.phase == "warmup":
            position = f"during warmup (exercise {state.exercise_idx + 1})"
        elif state.phase == "work":
            ex_name = state.exercises[state.exercise_idx]['name'] if state.exercise_idx < len(state.exercises) else "unknown"
            position = f"Round {state.round_num}, {ex_name}"
        elif state.phase == "cooldown":
            position = f"during cooldown (exercise {state.exercise_idx + 1})"
        else:
            position = "unknown position"
        
        return f"{state.focus} workout ({state.intensity}) interrupted at {position} ({age_str})"
