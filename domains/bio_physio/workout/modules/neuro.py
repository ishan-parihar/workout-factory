import time
import random

class CNSPrimer:
    def __init__(self):
        pass

    def run_primer(self, ui):
        """
        If user is stressed or foggy, run a 'Brain Game' to prime the CNS
        before physical activity.
        """
        ui.header("NEURO-PRIMING")
        ui.speak("Engaging Central Nervous System.")

        target = random.randint(10, 99)
        adder = random.randint(5, 15)
        correct_answer = target + adder

        start_time = time.time()
        ui.print_centered(f"CALCULATE: {target} + {adder}", ui.colors['WARNING'])

        try:
            ans = int(input(f"\n{' ' * 30}>> "))
        except:
            ans = 0

        elapsed = time.time() - start_time

        if ans == correct_answer and elapsed < 3:
            ui.print_centered(f"EXCELLENT. Reaction: {elapsed:.2f}s", ui.colors['GREEN'])
            ui.speak("Neural drive active.")
            return True
        else:
            ui.print_centered(f"Sub-optimal. Focus.", ui.colors['FAIL'])
            ui.speak("Focus is low. We will extend the warm-up.")
            time.sleep(2)
            return False

    def check_mindfulness(self, ui, bio_data):
        """
        Enforces mindfulness if missing.
        """
        if not bio_data['meditation']:
            ui.print_centered("! MISSING: Meditation habit not detected.", ui.colors['WARNING'])
            ui.print_centered("TIP: Do 2 min Box Breathing before starting.", ui.colors['OKBLUE'])
            # Could force a timer here if strictness is desired
            return False
        return True
