import pyttsx3

engine = pyttsx3.init()
engine.setProperty('rate', 175)  # natural speed

def speak(text: str):
    print("AI:", text)
    engine.say(text)
    engine.runAndWait()