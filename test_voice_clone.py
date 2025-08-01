#!/usr/bin/env python3
"""
Simple test script for voice cloning components.

This script helps verify that your setup is working correctly by testing
individual components before running the full bedtime story generator.
"""

import os
import sys
import subprocess
import tempfile
from pathlib import Path

def test_ffmpeg_installation():
    """Test if ffmpeg is available and working."""
    print("Testing ffmpeg installation...")
    try:
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, text=True, check=True)
        print("SUCCESS: FFmpeg is installed and working")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("ERROR: FFmpeg not found. Please install ffmpeg:")
        print("   macOS: brew install ffmpeg")
        print("   Ubuntu: sudo apt install ffmpeg")
        print("   Windows: Download from https://ffmpeg.org/")
        return False

def test_f5_tts_mlx():
    """Test if f5-tts-mlx is installed and working."""
    print("\nTesting f5-tts-mlx installation...")
    try:
        from f5_tts_mlx.generate import generate
        print("SUCCESS: f5-tts-mlx is installed and importable")
        return True
    except ImportError as e:
        print(f"ERROR: f5-tts-mlx import failed: {e}")
        print("   Install with: pip install f5-tts-mlx")
        return False

def test_soundfile():
    """Test if soundfile is installed."""
    print("\nTesting soundfile installation...")
    try:
        import soundfile as sf
        print("SUCCESS: soundfile is installed and importable")
        return True
    except ImportError as e:
        print(f"ERROR: soundfile import failed: {e}")
        print("   Install with: pip install soundfile")
        return False

def test_audio_preprocessing(audio_file_path):
    """Test audio preprocessing with ffmpeg."""
    if not os.path.exists(audio_file_path):
        print(f"\nERROR: Audio file not found: {audio_file_path}")
        return False
    
    print(f"\nTesting audio preprocessing with {audio_file_path}...")
    
    try:
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
            output_path = tmp_file.name
        
        cmd = [
            "ffmpeg", "-y",
            "-i", audio_file_path,
            "-ac", "1",
            "-ar", "24000", 
            "-sample_fmt", "s16",
            "-t", "10",
            output_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        
        if os.path.exists(output_path):
            # Check file size
            file_size = os.path.getsize(output_path)
            print(f"SUCCESS: Audio preprocessing successful. Output size: {file_size} bytes")
            os.unlink(output_path)  # Clean up
            return True
        else:
            print("ERROR: Audio preprocessing failed - no output file created")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"ERROR: Audio preprocessing failed: {e.stderr}")
        return False
    except Exception as e:
        print(f"ERROR: Audio preprocessing failed: {e}")
        return False

def test_simple_generation():
    """Test a simple F5-TTS generation."""
    print("\nTesting simple F5-TTS generation...")
    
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
        
        # Simple test generation
        generate(
            generation_text="This is a test of the voice cloning system.",
            ref_audio_path=ref_audio,
            ref_audio_text="Once upon a time, in the heart of a vast savannah glowing in golden sunlight, lived a little lion cub named Simba.",
            output_path=output_path,
            speed=1.0
        )
        
        if os.path.exists(output_path):
            file_size = os.path.getsize(output_path)
            print(f"SUCCESS: Simple generation successful. Output size: {file_size} bytes")
            os.unlink(output_path)  # Clean up
            return True
        else:
            print("ERROR: Simple generation failed - no output file created")
            return False
            
    except Exception as e:
        print(f"ERROR: Simple generation failed: {e}")
        return False

def test_text_chunking():
    """Test the text chunking functionality."""
    print("\nTesting text chunking...")
    
    test_text = """
    Once upon a time, in a magical forest far, far away, there lived a little rabbit named Luna. 
    Luna had the softest white fur and the brightest blue eyes you could ever imagine. Every night, 
    she would hop through the moonlit forest, visiting all her woodland friends. One evening, Luna 
    discovered a mysterious glowing flower that only bloomed under the starlight.
    """
    
    try:
        from voice_clone_bedtime_stories import VoiceCloneBedtimeStories
        
        generator = VoiceCloneBedtimeStories(speech_speed=0.8)
        chunks = generator.intelligent_text_chunking(test_text)
        
        print(f"SUCCESS: Text chunking successful. Created {len(chunks)} chunks:")
        for i, chunk in enumerate(chunks):
            print(f"   Chunk {i+1} ({len(chunk)} chars): {chunk[:50]}...")
        
        return True
        
    except Exception as e:
        print(f"ERROR: Text chunking failed: {e}")
        return False

def main():
    """Run all tests."""
    print("Voice Clone Setup Test")
    print("=" * 50)
    
    tests_passed = 0
    total_tests = 0
    
    # Basic dependency tests
    tests = [
        test_ffmpeg_installation,
        test_f5_tts_mlx,
        test_soundfile,
        test_text_chunking
    ]
    
    for test_func in tests:
        total_tests += 1
        if test_func():
            tests_passed += 1
    
    # Audio preprocessing test (if input file exists)
    input_file = "input.m4a"
    if os.path.exists(input_file):
        total_tests += 1
        if test_audio_preprocessing(input_file):
            tests_passed += 1
    else:
        print(f"\nWARNING: Skipping audio preprocessing test - {input_file} not found")
        print(f"   Place your 6-10 second reference audio as '{input_file}' to test this")
    
    # Simple generation test (if reference audio exists)
    ref_audio = "voice_clone_2_formatted.wav"
    if os.path.exists(ref_audio):
        total_tests += 1
        if test_simple_generation():
            tests_passed += 1
    else:
        print(f"\nWARNING: Skipping generation test - {ref_audio} not found")
        print(f"   This test requires the existing reference audio file")
    
    # Summary
    print("\n" + "=" * 50)
    print(f"Tests completed: {tests_passed}/{total_tests} passed")
    
    if tests_passed == total_tests:
        print("SUCCESS: All tests passed! Your setup is ready for voice cloning.")
    else:
        print("WARNING: Some tests failed. Please resolve the issues above before proceeding.")
        sys.exit(1)

if __name__ == "__main__":
    main() 