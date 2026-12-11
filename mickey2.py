import numpy as np
import sounddevice as sd

for dev in [1, 6, 12, 20]:
    try:
        print(f"\nDevice {dev}: {sd.query_devices(dev)['name']} - keep talking...")
        info = sd.query_devices(dev)
        rate = int(info["default_samplerate"])
        audio = sd.rec(int(4 * rate), samplerate=rate, channels=1,
                       dtype="float32", device=dev)
        sd.wait()
        print("  max volume:", round(float(np.abs(audio).max()), 4))
    except Exception as e:
        print("  failed:", e)