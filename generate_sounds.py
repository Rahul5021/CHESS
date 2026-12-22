
import math
import struct
import wave
from pathlib import Path

SAMPLE_RATE = 44100

ROOT = Path(__file__).resolve().parent

OUTPUT_DIRS = [
    ROOT / "sounds",
    ROOT / "web" / "public" / "sounds",
]


def generate_tone(frequency, duration, volume=0.4):
    samples = []

    for i in range(int(SAMPLE_RATE * duration)):
        t = i / SAMPLE_RATE

        attack = min(1.0, t / 0.005)
        decay = math.exp(-5 * t / duration)

        signal = (
            math.sin(2 * math.pi * frequency * t)
            * attack
            * decay
            * volume
        )

        samples.append(int(signal * 32767))

    return samples


def save_sound(filename, notes):
    samples = []

    for frequency, duration, volume in notes:
        samples.extend(
            generate_tone(frequency, duration, volume)
        )

    for directory in OUTPUT_DIRS:
        directory.mkdir(parents=True, exist_ok=True)

        with wave.open(str(directory / filename), "wb") as audio:
            audio.setnchannels(1)
            audio.setsampwidth(2)
            audio.setframerate(SAMPLE_RATE)

            audio.writeframes(
                struct.pack(f"<{len(samples)}h", *samples)
            )

    print(f"Generated: {filename}")


if __name__ == "__main__":
    save_sound("move-self.wav", [
        (520, 0.09, 0.35),
    ])

    save_sound("capture.wav", [
        (260, 0.08, 0.45),
        (180, 0.10, 0.30),
    ])

    save_sound("game_over.wav", [
        (392, 0.15, 0.35),
        (523, 0.15, 0.35),
        (659, 0.30, 0.35),
    ])

    save_sound("draw.wav", [
        (440, 0.18, 0.30),
        (330, 0.25, 0.30),
    ])

    print("All sounds generated successfully.")
