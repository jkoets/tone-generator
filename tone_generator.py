"""
tone_generator.py - Audio tone generator for brainwave/auditory experiments

Generates pure sine tones or binaural beats through the default audio output.
Designed for use with quality headphones (e.g., Bose QC). A quick script for
experimentation with auditory frequency response. 

Usage:
    python tone_generator.py                     # interactive mode
    python tone_generator.py -f 440 -d 3         # 440 Hz for 3 seconds
    python tone_generator.py --binaural 200 10   # 200 Hz carrier, 10 Hz beat
"""

import argparse
import numpy as np
import sounddevice as sd

SAMPLE_RATE = 44100         # Hz, standard CD-quality
DEFAULT_AMPLITUDE = 0.3     # 0.0 to 1.0 — keep modest, your ears will thank you
DEFAULT_DURATION = 5.0      # seconds
FADE_DURATION = 0.05        # seconds — prevents speaker pops at start/end


# ---------- Waveform generation ----------

def apply_fade(wave, sample_rate=SAMPLE_RATE, fade_duration=FADE_DURATION):
    """Apply linear fade-in/fade-out to prevent click artifacts."""
    fade_samples = int(fade_duration * sample_rate)
    if fade_samples * 2 >= len(wave):
        return wave
    wave = wave.copy()
    wave[:fade_samples] *= np.linspace(0, 1, fade_samples)
    wave[-fade_samples:] *= np.linspace(1, 0, fade_samples)
    return wave


def generate_tone(frequency, duration, amplitude=DEFAULT_AMPLITUDE,
                  sample_rate=SAMPLE_RATE):
    """Generate a single-channel sine wave at `frequency` Hz."""
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    wave = amplitude * np.sin(2 * np.pi * frequency * t)
    return apply_fade(wave, sample_rate).astype(np.float32)


def generate_binaural(base_freq, beat_freq, duration,
                      amplitude=DEFAULT_AMPLITUDE, sample_rate=SAMPLE_RATE):
    """
    Generate binaural beats as a stereo signal.
    Left  ear: base_freq
    Right ear: base_freq + beat_freq
    Perceived beat frequency = beat_freq (the brain extracts the difference).
    """
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    left = amplitude * np.sin(2 * np.pi * base_freq * t)
    right = amplitude * np.sin(2 * np.pi * (base_freq + beat_freq) * t)
    stereo = np.stack([apply_fade(left, sample_rate),
                       apply_fade(right, sample_rate)], axis=1)
    return stereo.astype(np.float32)


# ---------- Brainwave band reference ----------

def band_name(hz):
    """Return the conventional EEG band label for a given frequency."""
    if hz < 4:    return "Delta — deep sleep"
    if hz < 8:    return "Theta — meditation / drowsy"
    if hz < 13:   return "Alpha — relaxed / calm"
    if hz < 30:   return "Beta — alert / focused"
    return            "Gamma — high cognition"


# ---------- Playback ----------

def play_tone(frequency, duration, amplitude=DEFAULT_AMPLITUDE):
    print(f"  ♪ {frequency} Hz, {duration}s, amp={amplitude:.2f}")
    wave = generate_tone(frequency, duration, amplitude)
    sd.play(wave, SAMPLE_RATE)
    sd.wait()


def play_binaural(base_freq, beat_freq, duration,
                  amplitude=DEFAULT_AMPLITUDE):
    print(f"  ♪ Binaural — L:{base_freq} Hz  R:{base_freq + beat_freq} Hz  "
          f"({duration}s, amp={amplitude:.2f})")
    print(f"    Perceived beat: {beat_freq} Hz  [{band_name(beat_freq)}]")
    stereo = generate_binaural(base_freq, beat_freq, duration, amplitude)
    sd.play(stereo, SAMPLE_RATE)
    sd.wait()


# ---------- Interactive mode ----------

HELP_TEXT = """
Commands:
  <freq> [duration]                  pure tone, default 5s    e.g.  440
  b <base> <beat> [duration]         binaural beat            e.g.  b 200 10
  vol <0.0–1.0>                      set amplitude            e.g.  vol 0.2
  devices                            list audio output devices
  ?                                  show this help
  q                                  quit
"""

def interactive():
    print("Tone Generator — interactive mode")
    print(HELP_TEXT)
    amplitude = DEFAULT_AMPLITUDE

    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not line:
            continue
        cmd = line.split()

        try:
            head = cmd[0].lower()

            if head in ("q", "quit", "exit"):
                break
            elif head in ("?", "help", "h"):
                print(HELP_TEXT)
            elif head == "devices":
                print(sd.query_devices())
            elif head == "vol":
                amplitude = max(0.0, min(1.0, float(cmd[1])))
                print(f"  amplitude → {amplitude:.2f}")
            elif head in ("b", "binaural"):
                base = float(cmd[1])
                beat = float(cmd[2])
                dur = float(cmd[3]) if len(cmd) > 3 else DEFAULT_DURATION
                play_binaural(base, beat, dur, amplitude)
            else:
                freq = float(cmd[0])
                dur = float(cmd[1]) if len(cmd) > 1 else DEFAULT_DURATION
                play_tone(freq, dur, amplitude)

        except (ValueError, IndexError):
            print("  ! couldn't parse — type ? for help")
        except KeyboardInterrupt:
            sd.stop()
            print("\n  ⏹ stopped")


# ---------- CLI entry ----------

def main():
    parser = argparse.ArgumentParser(
        description="Audio tone generator for auditory experiments")
    parser.add_argument("-f", "--frequency", type=float,
                        help="Tone frequency in Hz")
    parser.add_argument("-d", "--duration", type=float, default=DEFAULT_DURATION,
                        help=f"Duration in seconds (default {DEFAULT_DURATION})")
    parser.add_argument("-a", "--amplitude", type=float, default=DEFAULT_AMPLITUDE,
                        help=f"Volume 0.0–1.0 (default {DEFAULT_AMPLITUDE})")
    parser.add_argument("--binaural", nargs=2, type=float,
                        metavar=("BASE", "BEAT"),
                        help="Binaural mode: BASE carrier Hz + BEAT difference Hz")
    parser.add_argument("-i", "--interactive", action="store_true",
                        help="Force interactive mode")
    args = parser.parse_args()

    if args.interactive or (args.frequency is None and args.binaural is None):
        interactive()
    elif args.binaural:
        play_binaural(args.binaural[0], args.binaural[1],
                      args.duration, args.amplitude)
    else:
        play_tone(args.frequency, args.duration, args.amplitude)


if __name__ == "__main__":
    main()
