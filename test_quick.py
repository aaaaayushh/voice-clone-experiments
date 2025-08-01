#!/usr/bin/env python3
"""
Quick test script to verify Metal/GPU compatibility fixes.

This script tests the core functionality without the full bedtime story generation.
"""

import os
import tempfile
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_single_generation():
    """Test a single chunk generation to verify Metal/GPU compatibility."""
    
    # Check if we have the reference audio
    ref_audio = "voice_clone_2_formatted.wav"
    if not os.path.exists(ref_audio):
        print(f"ERROR: Reference audio not found: {ref_audio}")
        print("   This test requires the existing reference audio file.")
        return False
    
    try:
        from f5_tts_mlx.generate import generate
        
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
            output_path = tmp_file.name
        
        print("Testing single generation (Metal/GPU compatibility)...")
        
        # Simple test generation
        generate(
            generation_text="This is a quick test to verify the system works correctly without Metal errors.",
            ref_audio_path=ref_audio,
            ref_audio_text="Once upon a time, in the heart of a vast savannah glowing in golden sunlight, lived a little lion cub named Simba.",
            output_path=output_path,
            speed=1.0
        )
        
        if os.path.exists(output_path):
            file_size = os.path.getsize(output_path)
            print(f"SUCCESS: Single generation successful! Output size: {file_size} bytes")
            print("SUCCESS: No Metal/GPU errors detected")
            os.unlink(output_path)  # Clean up
            return True
        else:
            print("ERROR: Generation failed - no output file created")
            return False
            
    except Exception as e:
        print(f"ERROR: Generation failed: {e}")
        return False

def test_text_chunking():
    """Test the text chunking functionality."""
    print("\nTesting text chunking...")
    
    test_text = """
    Once upon a time, in a magical forest far, far away, there lived a little rabbit named Luna. 
    Luna had the softest white fur and the brightest blue eyes you could ever imagine. Every night, 
    she would hop through the moonlit forest, visiting all her woodland friends.
    """
    
    try:
        from voice_clone_bedtime_stories import VoiceCloneBedtimeStories
        
        generator = VoiceCloneBedtimeStories()
        chunks = generator.intelligent_text_chunking(test_text)
        
        print(f"SUCCESS: Text chunking successful. Created {len(chunks)} chunks:")
        for i, chunk in enumerate(chunks):
            print(f"   Chunk {i+1} ({len(chunk)} chars): {chunk[:40]}...")
        
        return True
        
    except Exception as e:
        print(f"ERROR: Text chunking failed: {e}")
        return False

def test_sequential_processing():
    """Test sequential processing with multiple chunks."""
    
    # Check if we have the reference audio
    ref_audio = "voice_clone_2_formatted.wav"
    if not os.path.exists(ref_audio):
        print(f"\nWARNING: Skipping sequential test - {ref_audio} not found")
        return True
    
    print("\nTesting sequential processing with multiple chunks...")
    
    try:
        from voice_clone_bedtime_stories import VoiceCloneBedtimeStories
        
        generator = VoiceCloneBedtimeStories(speech_speed=0.8)  # Use slower speed for testing
        
        # Create small chunks for quick testing
        test_chunks = [
            "Hello, this is the first test chunk.",
            "This is the second chunk for testing.",
            "And this is the third and final chunk."
        ]
        
        ref_text = "Once upon a time, in the heart of a vast savannah glowing in golden sunlight, lived a little lion cub named Simba."
        
        # Test sequential generation
        audio_files = generator.sequential_audio_generation(
            test_chunks, ref_audio, ref_text
        )
        
        if audio_files and len(audio_files) == len(test_chunks):
            print(f"SUCCESS: Sequential processing successful! Generated {len(audio_files)} files")
            
            # Clean up generated files
            for file_path in audio_files:
                if os.path.exists(file_path):
                    os.unlink(file_path)
            
            # Clean up temp directory
            generator.cleanup()
            return True
        else:
            print(f"ERROR: Sequential processing failed. Expected {len(test_chunks)} files, got {len(audio_files) if audio_files else 0}")
            return False
            
    except Exception as e:
        print(f"ERROR: Sequential processing failed: {e}")
        return False

def main():
    """Run quick compatibility tests."""
    print("Quick Metal/GPU Compatibility Test")
    print("=" * 50)
    
    tests_passed = 0
    total_tests = 0
    
    # Test 1: Single generation
    total_tests += 1
    if test_single_generation():
        tests_passed += 1
    
    # Test 2: Text chunking
    total_tests += 1
    if test_text_chunking():
        tests_passed += 1
    
    # Test 3: Sequential processing (if reference audio available)
    if os.path.exists("voice_clone_2_formatted.wav"):
        total_tests += 1
        if test_sequential_processing():
            tests_passed += 1
    else:
        print("\nWARNING: Skipping sequential processing test - reference audio not found")
    
    # Summary
    print("\n" + "=" * 50)
    print(f"Quick tests completed: {tests_passed}/{total_tests} passed")
    
    if tests_passed == total_tests:
        print("SUCCESS: All tests passed! Metal/GPU compatibility fixes are working.")
        print("INFO: You can now run the full bedtime story generator safely.")
    else:
        print("WARNING: Some tests failed. Please check the error messages above.")
        return False
    
    return True

if __name__ == "__main__":
    main() 