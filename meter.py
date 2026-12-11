import numpy as np
import sounddevice as sd
import time

print("Default input:", sd.query_devices(kind="input")["name"])
print("\nAll input devices:")
for i, d in enumerate(sd.query_devices()):
    if d["max_input_channels"] > 0:
        print(f"  {i}: {d['name']}")

def cb(indata, frames, t, status):
    level = float(np.sqrt(np.mean(indata ** 2)))
    print("#" * int(level * 200), round(level, 4))

print("\nTalk now for 10 seconds...")
with sd.InputStream(samplerate=16000, channels=1, callback=cb):
    time.sleep(10)