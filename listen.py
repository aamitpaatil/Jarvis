import queue
import collections
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

SAMPLE_RATE = 16000
BLOCK = 480                  # 30 ms per block
BPS = SAMPLE_RATE / BLOCK    # blocks per second
SILENCE_SECONDS = 1.0        # quiet time that ends a sentence
MIN_LOUD_BLOCKS = 8          # ignore tiny noises
MAX_SECONDS = 15             # safety stop
HINT = "Jarvis, GitHub, GitLab, Terraform, Terragrunt, Kubernetes, AWS, Python, Ravana, Ramayana, YouTube, Notepad, Calculator, File Explorer, Steam, Gmail."

model = WhisperModel("base", device="cpu", compute_type="int8")


def rms(block):
    return float(np.sqrt(np.mean(block ** 2)))


def listen():
    q = queue.Queue()

    def callback(indata, frame_count, time_info, status):
        q.put(indata.copy().flatten())

    pre_roll = collections.deque(maxlen=10)
    recorded = []
    speaking = False
    silence_blocks = 0
    loud_blocks = 0

    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="float32",
                        blocksize=BLOCK, callback=callback):
        for _ in range(10):          # skip the blank startup audio
            q.get()
        noise = [rms(q.get()) for _ in range(int(0.5 * BPS))]
        threshold = min(max(float(np.median(noise)) * 3, 0.03), 0.06)
        print(f"(noise {np.mean(noise):.4f}, threshold {threshold:.4f}) listening...")

        while True:
            block = q.get()
            loud = rms(block) > threshold

            if not speaking:
                pre_roll.append(block)
                if loud:
                    speaking = True
                    recorded = list(pre_roll)
                    loud_blocks = 1
            else:
                recorded.append(block)
                if len(recorded) > MAX_SECONDS * BPS:
                    break
                if loud:
                    loud_blocks += 1
                    silence_blocks = 0
                else:
                    silence_blocks += 1
                    if silence_blocks > SILENCE_SECONDS * BPS:
                        break

    if loud_blocks < MIN_LOUD_BLOCKS:
        return ""

    audio = np.concatenate(recorded)
    segments, info = model.transcribe(audio, language="en", beam_size=1,
                                      vad_filter=True, initial_prompt=HINT)
    return " ".join(seg.text for seg in segments).strip()


if __name__ == "__main__":
    while True:
        print("You said:", listen())