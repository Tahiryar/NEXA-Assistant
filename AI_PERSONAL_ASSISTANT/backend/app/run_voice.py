from app.voice.speech_to_text import listen_voice
from app.voice.text_to_speech import speak
from app.core.brain import get_ai_response

print("🎤 AI Voice Assistant Started...")

while True:

    user_input = listen_voice()

    if not user_input:
        continue

    user_input = user_input.lower()

    if "stop" in user_input:
        speak("Goodbye")
        break

    response = get_ai_response(user_input)

    speak(response)