#!/usr/bin/env python3
"""
Simple test script to verify pause/resume functionality.
Press SPACEBAR to pause/resume the timer.
Press Ctrl+C to exit.
"""

import time
from domains.bio_physio.workout.ui.keyboard_input import KeyboardInputHandler

def main():
    print("=== Pause/Resume Test ===")
    print("Press SPACEBAR to pause/resume")
    print("Press Ctrl+C to exit\n")
    
    keyboard_handler = KeyboardInputHandler()
    keyboard_handler.start()
    
    try:
        duration = 10  # 10 second test
        start_time = time.time()
        total_pause_time = 0
        last_pause_state = False
        
        while time.time() - start_time - total_pause_time < duration:
            is_paused = keyboard_handler.get_pause_state()
            
            # Detect pause state changes
            if is_paused and not last_pause_state:
                print("\n⏸  PAUSED - Press SPACEBAR to resume")
                pause_start = time.time()
                last_pause_state = True
            elif not is_paused and last_pause_state:
                pause_duration = time.time() - pause_start
                total_pause_time += pause_duration
                print(f"▶  RESUMED (paused for {pause_duration:.1f}s)\n")
                last_pause_state = False
            
            # Update timer display (only when not handling pause transition)
            if not is_paused or last_pause_state:
                elapsed = time.time() - start_time - total_pause_time
                remaining = duration - elapsed
                
                status = "[PAUSED]" if is_paused else "[RUNNING]"
                print(f"\r{status} Time remaining: {remaining:.1f}s  ", end='', flush=True)
            
            time.sleep(0.1)
        
        print("\n\n✓ Test completed successfully!")
        print(f"Total pause time: {total_pause_time:.1f}s")
        
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    finally:
        keyboard_handler.stop()
        print("Keyboard handler stopped")

if __name__ == "__main__":
    main()
