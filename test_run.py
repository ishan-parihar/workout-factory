#!/usr/bin/env python3
import sys
import traceback

# Write output to file so we can see it
output_file = "/home/ishanp/Documents/GitHub/Workout-Factory/test_output.txt"

with open(output_file, "w") as f:
    f.write("Starting import tests...\n")
    f.flush()
    
    try:
        f.write("Importing main module...\n")
        f.flush()
        from domains.bio_physio.workout import main
        f.write("SUCCESS: Main module imported!\n")
        f.flush()
        
        f.write("Running main...\n")
        f.flush()
        main.run_system()
        
    except Exception as e:
        f.write(f"ERROR: {e}\n")
        f.write(traceback.format_exc())
        f.flush()
        sys.exit(1)
