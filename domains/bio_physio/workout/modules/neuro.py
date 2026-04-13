import time
import random

class CNSPrimer:
    def __init__(self):
        pass

    def should_run_primer(self, bio_data, readiness):
        """
        Determine if CNS primer should run based on bio data and readiness.
        """
        # Run primer if user is stressed or has low readiness
        stress_level = bio_data.get('stress_level', 5)
        meditation = bio_data.get('meditation', False)
        
        return stress_level > 7 or readiness < 6 or not meditation

    def run_primer(self, voice, input_handler, bio_data, readiness):
        """
        If user is stressed or foggy, run a 'Brain Game' to prime the CNS
        before physical activity.
        
        Args:
            voice: VoiceEngine instance for speech
            input_handler: InputHandler instance for user input
            bio_data: Bio sensor data
            readiness: Current readiness score
            
        Returns:
            bool: True if primer successful, False if extended warmup needed
        """
        if not self.should_run_primer(bio_data, readiness):
            return True  # No primer needed
            
        # Connect voice to input handler for speech during primer
        voice.set_caption_callback(input_handler.set_caption)
        
        # Neuro-priming phase
        voice.speak("Engaging Central Nervous System.")
        voice.wait_for_queue(timeout=30)  # Wait for announcement to complete
        
        # Brain game
        target = random.randint(10, 99)
        adder = random.randint(5, 15)
        correct_answer = target + adder

        input_handler.clear()
        input_handler.header("NEURO-PRIMING")
        print(f"\n{' ' * 30}CALCULATE: {target} + {adder}")
        
        start_time = time.time()
        try:
            ans = input_handler._safe_input(f"\n{' ' * 30}>> ")
            ans = int(ans)
        except:
            ans = 0

        elapsed = time.time() - start_time

        if ans == correct_answer and elapsed < 3:
            print(f"{' ' * 30}EXCELLENT. Reaction: {elapsed:.2f}s")
            voice.speak("Neural drive active.")
            voice.wait_for_queue(timeout=30)  # Wait for announcement to complete
            return True
        else:
            print(f"{' ' * 30}Sub-optimal. Focus.")
            voice.speak("Focus is low. We will extend the warm-up.")
            voice.wait_for_queue(timeout=30)  # Wait for announcement to complete
            return False

    def check_mindfulness(self, input_handler, bio_data):
        """
        Enforces mindfulness if missing.
        """
        if not bio_data.get('meditation', False):
            input_handler.clear()
            input_handler.header("MINDFULNESS CHECK")
            print("! MISSING: Meditation habit not detected.")
            print("TIP: Do 2 min Box Breathing before starting.")
            input_handler._safe_input("\nPress Enter to acknowledge...")
            return False
        return True
