"""
Main Application – integrates STT, TTS, and Business Logic.

Dependencies (see requirements.txt):
    pip install SpeechRecognition pyttsx3 pyaudio
"""

import sys
import speech_recognition as sr
import pyttsx3

from business_logic import BusinessLogic, State


# ── TTS helpers ──────────────────────────────────────────────────────────────

def init_tts() -> pyttsx3.Engine:
    engine = pyttsx3.init()
    engine.setProperty("rate", 150)       # words per minute
    engine.setProperty("volume", 0.95)
    # Prefer a female voice if available
    voices = engine.getProperty("voices")
    for voice in voices:
        if "female" in voice.name.lower() or "zira" in voice.name.lower():
            engine.setProperty("voice", voice.id)
            break
    return engine


def speak(engine: pyttsx3.Engine, text: str) -> None:
    print(f"\n  Aria: {text}")
    engine.say(text)
    engine.runAndWait()


# ── STT helpers ──────────────────────────────────────────────────────────────

def listen(recognizer: sr.Recognizer, mic: sr.Microphone) -> str | None:
    """Record one utterance and return the recognised text, or None on failure."""
    with mic as source:
        print("\n  [Listening…]  (speak now)")
        recognizer.adjust_for_ambient_noise(source, duration=0.4)
        try:
            audio = recognizer.listen(source, timeout=6, phrase_time_limit=12)
        except sr.WaitTimeoutError:
            return None

    try:
        text = recognizer.recognize_google(audio)
        print(f"  You said: \"{text}\"")
        return text
    except sr.UnknownValueError:
        print("  [STT] Could not understand audio.")
        return None
    except sr.RequestError as exc:
        print(f"  [STT] Service error: {exc}")
        return None


# ── Main application loop ────────────────────────────────────────────────────

def main() -> None:
    print("=" * 50)
    print("  Voice Assistant – Assignment #4")
    print("=" * 50)

    # Initialise all three components
    bl      = BusinessLogic()
    engine  = init_tts()
    rec     = sr.Recognizer()
    mic     = sr.Microphone()

    # IDLE → GREETING
    bl.transition(State.GREETING)
    speak(engine, bl.get_greeting())

    # GREETING → LISTENING
    bl.transition(State.LISTENING)

    consecutive_failures = 0

    while bl.state not in (State.FAREWELL, State.IDLE):

        text = listen(rec, mic)

        if text is None:
            consecutive_failures += 1
            if consecutive_failures >= 3:
                speak(engine, "I haven't heard anything for a while. Goodbye!")
                bl.transition(State.FAREWELL)
                break
            speak(engine, "I didn't catch that. Please try again.")
            continue

        consecutive_failures = 0

        # LISTENING → PROCESSING
        bl.transition(State.PROCESSING)
        response, farewell = bl.process_input(text)

        # PROCESSING → ANSWERING
        bl.transition(State.ANSWERING)

        if farewell:
            # ANSWERING → FAREWELL
            bl.transition(State.FAREWELL)
            speak(engine, bl.get_farewell())
        else:
            speak(engine, response)
            # ANSWERING → LISTENING  (continue the conversation)
            bl.transition(State.LISTENING)

    # FAREWELL → IDLE
    bl.transition(State.IDLE)
    print("\n  Session ended. Goodbye!\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n  Interrupted by user.")
        sys.exit(0)
