import numpy as np
import sounddevice as sd

print(sd.query_devices(1))
print("Speak now...")
audio = sd.rec(int(6 * 16000), samplerate=16000, channels=1,
               dtype="float32", device=1)
sd.wait()
print("max volume:", float(np.abs(audio).max()))