Audio tone generator for brain/auditory experiments

Generates pure sine tones or binaural beats through the default audio output.
Designed for use with quality headphones (e.g., Bose QC). A quick script for
experimentation with auditory frequency response. 

Usage:
    python tone_generator.py                     # interactive mode
    python tone_generator.py -f 440 -d 3         # 440 Hz for 3 seconds
    python tone_generator.py --binaural 200 10   # 200 Hz carrier, 10 Hz beat


Quickstart:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python tone_generator.py
```

A few things you can try in interactive mode:
```
> 440              # standard A - sanity check it's working
> 440 2            # 2 seconds instead of 5
> vol 0.15         # turn it down for high frequencies
> b 200 10         # 200 Hz carrier, 10 Hz alpha-band beat
> b 150 6          # theta range - drowsy/meditative
> b 200 20         # beta range - alert/focused
> devices          # if QC headphones aren't the default output
```