import brain
import speak
import listen


while True:
    word = listen.listen()
    if not word:
        continue
    if word.lower() in ["exit", "quit", "stop"]:
            break
    response = brain.think(word)
    print(response)
    speak.speak(response)
    