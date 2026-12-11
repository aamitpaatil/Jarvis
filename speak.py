import asyncio
import os
import edge_tts
import pygame

VOICE = "en-IN-NeerjaNeural"

async def _generate(text, path):
    await edge_tts.Communicate(text, VOICE).save(path)

def speak(text):
    path = "reply.mp3"
    asyncio.run(_generate(text, path))
    pygame.mixer.init()
    pygame.mixer.music.load(path)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        pygame.time.wait(100)
    pygame.mixer.music.unload()
    os.remove(path)

if __name__ == "__main__":
    speak("Hello Amit, I am Jarvis.")