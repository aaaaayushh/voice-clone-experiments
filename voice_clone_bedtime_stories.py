#!/usr/bin/env python3
"""
Voice Clone Bedtime Stories Generator

This script mimics how a voice cloning app would work:
1. Takes a short reference audio clip (6-10s)
2. Formats it properly using ffmpeg
3. Uses F5-TTS-MLX quantized model for on-device inference
4. Generates bedtime stories using intelligent text chunking
5. Processes chunks in parallel for optimal performance
6. Concatenates audio chunks into final bedtime story

Author: Voice Clone Experiments
"""

import os
import re
import subprocess
import tempfile
import logging
from pathlib import Path
from typing import List, Optional
# Note: Removed ThreadPoolExecutor import - sequential processing required for Metal/GPU compatibility
import numpy as np
import soundfile as sf
from f5_tts_mlx.generate import generate

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class VoiceCloneBedtimeStories:
    """Main class for generating bedtime stories with voice cloning."""
    
    def __init__(self, max_chunk_length: int = 150, speech_speed: float = 0.8):
        """
        Initialize the voice clone bedtime stories generator.
        
        Args:
            max_chunk_length: Maximum characters per text chunk (default 150)
            speech_speed: Speed of generated speech (0.5=very slow, 1.0=normal, 1.5=fast)
                         For bedtime stories, 0.7-0.8 is recommended for soothing pace
        """
        self.max_chunk_length = max_chunk_length
        self.speech_speed = speech_speed
        self.temp_dir = Path(tempfile.mkdtemp(prefix="voice_clone_"))
        logger.info(f"Temporary directory: {self.temp_dir}")
        logger.info(f"Speech speed set to: {speech_speed}x (slower is more soothing for bedtime)")
        logger.info("Note: Using F5-TTS-MLX with sequential processing for stability")
        
    def preprocess_audio(self, input_path: str, output_path: str, duration: int = 10) -> bool:
        """
        Preprocess audio using ffmpeg to format for F5-TTS.
        
        Args:
            input_path: Path to input audio file
            output_path: Path to output formatted audio file
            duration: Maximum duration in seconds (default 10s)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            cmd = [
                "ffmpeg", "-y",  # -y to overwrite output files
                "-i", input_path,
                "-ac", "1",  # mono
                "-ar", "24000",  # 24kHz sample rate
                "-sample_fmt", "s16",  # 16-bit samples
                "-t", str(duration),  # limit duration
                output_path
            ]
            
            logger.info(f"Preprocessing audio: {input_path} -> {output_path}")
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            
            if os.path.exists(output_path):
                logger.info("Audio preprocessing completed successfully")
                return True
            else:
                logger.error("Output file not created")
                return False
                
        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg error: {e.stderr}")
            return False
        except Exception as e:
            logger.error(f"Audio preprocessing failed: {e}")
            return False
    
    def intelligent_text_chunking(self, text: str) -> List[str]:
        """
        Chunk text intelligently, respecting sentence boundaries and clause breaks.
        
        Args:
            text: Input text to chunk
            
        Returns:
            List of text chunks
        """
        # Clean up the text
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Define sentence and clause boundary patterns
        # This regex looks for:
        # - Period, question mark, exclamation mark followed by space and capital letter
        # - Semicolons
        # - Commas followed by coordinating conjunctions
        boundary_pattern = r'(?<=[.!?])\s+(?=[A-Z])|(?<=;)\s*|(?<=,)\s+(?=and|but|or|nor|for|yet|so)\s+'
        
        # Split by major boundaries first
        potential_chunks = re.split(boundary_pattern, text)
        
        chunks = []
        current_chunk = ""
        
        for segment in potential_chunks:
            segment = segment.strip()
            if not segment:
                continue
                
            # Check if adding this segment would exceed the limit
            if len(current_chunk) + len(segment) + 1 <= self.max_chunk_length:
                if current_chunk:
                    current_chunk += " " + segment
                else:
                    current_chunk = segment
            else:
                # If current chunk is not empty, save it
                if current_chunk:
                    chunks.append(current_chunk.strip())
                
                # If the segment itself is too long, split it further
                if len(segment) > self.max_chunk_length:
                    words = segment.split()
                    temp_chunk = ""
                    for word in words:
                        if len(temp_chunk) + len(word) + 1 <= self.max_chunk_length:
                            if temp_chunk:
                                temp_chunk += " " + word
                            else:
                                temp_chunk = word
                        else:
                            if temp_chunk:
                                chunks.append(temp_chunk.strip())
                            temp_chunk = word
                    current_chunk = temp_chunk
                else:
                    current_chunk = segment
        
        # Don't forget the last chunk
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        # Post-process to ensure no chunk is too short or too long
        final_chunks = []
        for chunk in chunks:
            if len(chunk.strip()) < 20:  # Too short, try to merge with previous
                if final_chunks and len(final_chunks[-1]) + len(chunk) + 1 <= self.max_chunk_length:
                    final_chunks[-1] += " " + chunk.strip()
                else:
                    final_chunks.append(chunk.strip())
            else:
                final_chunks.append(chunk.strip())
        
        logger.info(f"Text chunked into {len(final_chunks)} segments")
        for i, chunk in enumerate(final_chunks):
            logger.debug(f"Chunk {i+1}: {chunk[:50]}... ({len(chunk)} chars)")
            
        return final_chunks
    
    def generate_single_chunk(self, chunk_data: tuple) -> Optional[str]:
        """
        Generate audio for a single text chunk.
        
        Args:
            chunk_data: Tuple of (chunk_index, text_chunk, ref_audio_path, ref_text)
            
        Returns:
            Path to generated audio file or None if failed
        """
        chunk_index, text_chunk, ref_audio_path, ref_text = chunk_data
        
        try:
            output_path = self.temp_dir / f"chunk_{chunk_index:03d}.wav"
            
            logger.info(f"Generating chunk {chunk_index}: {text_chunk[:50]}...")
            
            # Use F5-TTS-MLX for on-device inference
            # Note: Quantization is handled at model loading time, not per-generation
            generate(
                generation_text=text_chunk,
                ref_audio_path=ref_audio_path,
                ref_audio_text=ref_text,
                output_path=str(output_path),
                speed=self.speech_speed  # Configurable speed for soothing bedtime stories
            )
            
            if output_path.exists():
                logger.info(f"Successfully generated chunk {chunk_index}")
                return str(output_path)
            else:
                logger.error(f"Failed to generate chunk {chunk_index}")
                return None
                
        except Exception as e:
            logger.error(f"Error generating chunk {chunk_index}: {e}")
            return None
    
    def sequential_audio_generation(self, text_chunks: List[str], ref_audio_path: str, 
                                  ref_text: str) -> List[str]:
        """
        Generate audio for multiple text chunks sequentially.
        
        Note: Sequential processing is required because F5-TTS-MLX uses Metal/GPU 
        which doesn't support concurrent access from multiple threads.
        
        Args:
            text_chunks: List of text chunks to process
            ref_audio_path: Path to reference audio file
            ref_text: Transcription of reference audio
            
        Returns:
            List of paths to generated audio files
        """
        logger.info(f"Starting sequential generation of {len(text_chunks)} chunks")
        logger.info("Note: Using sequential processing for Metal/GPU compatibility")
        
        generated_files = []
        
        for i, chunk in enumerate(text_chunks):
            logger.info(f"Processing chunk {i+1}/{len(text_chunks)}")
            
            chunk_data = (i, chunk, ref_audio_path, ref_text)
            result = self.generate_single_chunk(chunk_data)
            
            if result:
                generated_files.append(result)
                logger.info(f"SUCCESS: Chunk {i+1} completed successfully")
            else:
                logger.error(f"ERROR: Chunk {i+1} failed to generate")
                # Continue with remaining chunks even if one fails
        
        logger.info(f"Successfully generated {len(generated_files)}/{len(text_chunks)} chunks")
        return generated_files
    
    def concatenate_audio_chunks(self, audio_files: List[str], output_path: str, 
                               pause_duration: float = 0.2) -> bool:
        """
        Concatenate audio chunks into final output with smooth transitions.
        
        Args:
            audio_files: List of paths to audio chunk files
            output_path: Path for final concatenated audio
            pause_duration: Pause duration in seconds between chunks
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not audio_files:
                logger.error("No audio files to concatenate")
                return False
            
            logger.info(f"Concatenating {len(audio_files)} audio chunks")
            
            # Read first audio file to get sample rate and format
            first_audio, sample_rate = sf.read(audio_files[0])
            
            # Initialize list to store all audio segments
            audio_segments = [first_audio]
            
            # Create silence for pauses between chunks
            pause_samples = int(pause_duration * sample_rate)
            silence = np.zeros(pause_samples, dtype=first_audio.dtype)
            
            # Load and combine remaining audio files
            for audio_file in audio_files[1:]:
                try:
                    audio_data, file_sample_rate = sf.read(audio_file)
                    
                    # Ensure consistent sample rate
                    if file_sample_rate != sample_rate:
                        logger.warning(f"Sample rate mismatch in {audio_file}: {file_sample_rate} vs {sample_rate}")
                        # For now, skip files with different sample rates
                        # In production, you might want to resample
                        continue
                    
                    # Add pause and then the audio segment
                    audio_segments.append(silence)
                    audio_segments.append(audio_data)
                    
                except Exception as e:
                    logger.warning(f"Failed to load audio file {audio_file}: {e}")
                    continue
            
            # Concatenate all segments
            final_audio = np.concatenate(audio_segments)
            
            # Write final audio file
            sf.write(output_path, final_audio, sample_rate)
            logger.info(f"Final audio saved to: {output_path}")
            
            # Log final duration
            duration_minutes = len(final_audio) / sample_rate / 60
            logger.info(f"Final audio duration: {duration_minutes:.2f} minutes")
            
            return True
            
        except Exception as e:
            logger.error(f"Audio concatenation failed: {e}")
            return False
    
    def generate_bedtime_story(self, story_text: str, ref_audio_path: str, 
                             ref_audio_text: str, output_path: str) -> bool:
        """
        Complete pipeline to generate a bedtime story with voice cloning.
        
        Args:
            story_text: The bedtime story text
            ref_audio_path: Path to reference audio file
            ref_audio_text: Transcription of reference audio
            output_path: Path for final generated story audio
            
        Returns:
            True if successful, False otherwise
        """
        logger.info("Starting bedtime story generation pipeline")
        
        try:
            # Step 1: Preprocess reference audio
            processed_audio_path = self.temp_dir / "processed_reference.wav"
            if not self.preprocess_audio(ref_audio_path, str(processed_audio_path)):
                logger.error("Audio preprocessing failed")
                return False
            
            # Step 2: Chunk the story text intelligently
            text_chunks = self.intelligent_text_chunking(story_text)
            if not text_chunks:
                logger.error("Text chunking failed")
                return False
            
            # Step 3: Generate audio chunks sequentially (required for Metal/GPU compatibility)
            audio_files = self.sequential_audio_generation(
                text_chunks, str(processed_audio_path), ref_audio_text
            )
            
            if not audio_files:
                logger.error("No audio chunks were generated successfully")
                return False
            
            # Step 4: Concatenate chunks into final story
            success = self.concatenate_audio_chunks(audio_files, output_path)
            
            if success:
                logger.info(f"Bedtime story generation completed successfully: {output_path}")
            
            return success
            
        except Exception as e:
            logger.error(f"Bedtime story generation failed: {e}")
            return False
    
    def cleanup(self):
        """Clean up temporary files."""
        try:
            import shutil
            shutil.rmtree(self.temp_dir)
            logger.info("Temporary files cleaned up")
        except Exception as e:
            logger.warning(f"Failed to clean up temporary files: {e}")

# Sample bedtime stories
SAMPLE_STORIES = {
    "the_magic_forest": """
Once upon a time, in a magical forest far, far away, there lived a little rabbit named Luna. 
Luna had the softest white fur and the brightest blue eyes you could ever imagine. Every night, 
she would hop through the moonlit forest, visiting all her woodland friends.

One evening, Luna discovered a mysterious glowing flower that only bloomed under the starlight. 
The flower whispered ancient secrets of the forest, telling tales of brave animals who helped 
each other in times of need. Luna learned that the greatest magic of all was kindness and friendship.

As the night grew deeper, Luna shared the flower's wisdom with a lost baby deer, helping him 
find his way back to his family. The grateful deer's mother blessed Luna with the gift of 
sweet dreams for all the forest creatures.

From that night forward, whenever children around the world closed their eyes to sleep, 
Luna would sprinkle magical dream dust from her special flower, ensuring everyone had 
the most wonderful, peaceful dreams. And they all slept happily ever after.
"""
}

def main():
    """Main function demonstrating the voice cloning bedtime story generator."""
    
    # Configuration
    ref_audio_path = "input.wav"  # User's reference audio
    ref_audio_text = "Once upon a time, in the heart of a vast savannah glowing in golden sunlight, lived a little lion cub named Simba."
    
    # Initialize the generator for on-device inference
    # Speed options: 0.6=very slow, 0.7=slow, 0.8=relaxed, 0.9=slightly slow, 1.0=normal
    generator = VoiceCloneBedtimeStories(speech_speed=0.75)  # Relaxed pace for bedtime
    
    try:
        # Check if reference audio exists
        if not os.path.exists(ref_audio_path):
            logger.error(f"Reference audio file not found: {ref_audio_path}")
            logger.info("Please place your 6-10 second reference audio file as 'input.wav'")
            return
        
        # Generate bedtime stories
        for story_name, story_text in SAMPLE_STORIES.items():
            output_path = f"bedtime_story_{story_name}.wav"
            logger.info(f"\n{'='*60}")
            logger.info(f"Generating bedtime story: {story_name}")
            logger.info(f"{'='*60}")
            
            success = generator.generate_bedtime_story(
                story_text=story_text,
                ref_audio_path=ref_audio_path,
                ref_audio_text=ref_audio_text,
                output_path=output_path
            )
            
            if success:
                logger.info(f"SUCCESS: Successfully generated: {output_path}")
            else:
                logger.error(f"ERROR: Failed to generate: {output_path}")
        
        logger.info(f"\n{'='*60}")
        logger.info("All bedtime stories generation completed!")
        logger.info("Files generated:")
        for story_name in SAMPLE_STORIES.keys():
            output_file = f"bedtime_story_{story_name}.wav"
            if os.path.exists(output_file):
                logger.info(f"  SUCCESS: {output_file}")
            else:
                logger.info(f"  ERROR: {output_file} (failed)")
                
    except KeyboardInterrupt:
        logger.info("Generation interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    finally:
        # Cleanup temporary files
        generator.cleanup()

if __name__ == "__main__":
    main() 