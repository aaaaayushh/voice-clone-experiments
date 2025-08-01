#!/usr/bin/env python3
"""
Speech Speed Test Script

This script generates the same short story at different speeds so you can 
find the perfect pace for your bedtime stories.
"""

import os
import logging
from voice_clone_bedtime_stories import VoiceCloneBedtimeStories

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_speech_speeds():
    """Generate the same story at different speeds for comparison."""
    
    # Check if reference audio exists
    ref_audio_path = "input.wav"
    if not os.path.exists(ref_audio_path):
        print(f"ERROR: Reference audio not found: {ref_audio_path}")
        print("   Please place your reference audio file to test speech speeds.")
        return False
    
    # Short test story
    test_story = """
    Once upon a time, there was a gentle moonbeam who loved to visit sleeping children. 
    The moonbeam would dance softly through their windows, bringing peaceful dreams 
    and sweet lullabies that carried them to the land of sleep.
    """
    
    ref_audio_text = "Once upon a time, in the heart of a vast savannah glowing in golden sunlight, lived a little lion cub named Simba."
    
    # Different speeds to test
    speed_tests = [
        (0.6, "very_slow", "Very Slow (Very Soothing)"),
        (0.7, "slow", "Slow (Relaxing)"),
        (0.8, "relaxed", "Relaxed (Recommended)"),
        (0.9, "slightly_slow", "Slightly Slow"),
        (1.0, "normal", "Normal Speed")
    ]
    
    print("Testing Different Speech Speeds for Bedtime Stories")
    print("=" * 60)
    print("This will generate the same short story at different speeds.")
    print("Listen to each one to find your preferred pace.\n")
    
    successful_generations = 0
    
    for speed, filename_suffix, description in speed_tests:
        print(f"Generating: {description} (speed={speed}x)")
        
        try:
            # Initialize generator with specific speed
            generator = VoiceCloneBedtimeStories(speech_speed=speed)
            
            # Generate story
            output_path = f"speed_test_{filename_suffix}.wav"
            success = generator.generate_bedtime_story(
                story_text=test_story,
                ref_audio_path=ref_audio_path,
                ref_audio_text=ref_audio_text,
                output_path=output_path
            )
            
            if success:
                print(f"   SUCCESS: Generated: {output_path}")
                successful_generations += 1
            else:
                print(f"   ERROR: Failed to generate {output_path}")
            
            # Cleanup temp files
            generator.cleanup()
            
        except Exception as e:
            print(f"Error generating {description}: {e}")
        
        print()  # Empty line for readability
    
    # Summary
    print("=" * 60)
    print(f"Generated {successful_generations}/{len(speed_tests)} speed variations")
    
    if successful_generations > 0:
        print("\nListen to the generated files to choose your preferred speed:")
        for speed, filename_suffix, description in speed_tests:
            output_path = f"speed_test_{filename_suffix}.wav"
            if os.path.exists(output_path):
                print(f"   • {output_path} - {description}")
        
        print("\nRecommendations:")
        print("   • For very young children (2-4): Use 0.6x (very_slow)")
        print("   • For young children (4-6): Use 0.7x (slow)")  
        print("   • For school age (6-10): Use 0.8x (relaxed)")
        print("   • For older children (10+): Use 0.9x (slightly_slow)")
        
        print("\nTo use your preferred speed in the main script:")
        print("   Edit voice_clone_bedtime_stories.py and change:")
        print("   generator = VoiceCloneBedtimeStories(speech_speed=0.8)  # Your preferred speed")
        
    return successful_generations > 0

def main():
    """Main function to test speech speeds."""
    success = test_speech_speeds()
    
    if not success:
        print("WARNING: No speed tests were generated successfully.")
        print("   Make sure you have your reference audio file ready.")
    
if __name__ == "__main__":
    main() 