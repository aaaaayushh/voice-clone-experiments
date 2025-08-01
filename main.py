from f5_tts_mlx.generate import generate


def main():
    generate(
        generation_text="Once upon a time, there lived a king.  He was a wise and just ruler, and his kingdom was prosperous and peaceful.",
        ref_audio_path="voice_clone_2_formatted.wav",
        ref_audio_text="Once upon a time, in the heart of a vast savannah glowing in golden sunlight, lived a little lion cub named Simba.",
        output_path="voice_demo_output_1.wav",
        speed=0.9,
    )


if __name__ == "__main__":
    main()