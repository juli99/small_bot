# Assignment #4 – Speech Recognition App with Business Logic

**Student:** Yulia  
**Date:** June 2026  

---

## 1. Overview

This project builds a conversational voice assistant by integrating three components:

| Component | Role | Library |
|-----------|------|---------|
| STT | Converts microphone audio → text | `SpeechRecognition` (Google API) |
| TTS | Converts text → spoken audio | `pyttsx3` |
| BL  | Decides what to say and when | Custom `BusinessLogic` class |

---

## 2. Business Logic State Machine

### 2.1 States

| State | Description |
|-------|-------------|
| `IDLE` | Application is inactive, waiting to start |
| `GREETING` | Assistant introduces itself and greets the user by name |
| `LISTENING` | Microphone is open, waiting for user speech |
| `PROCESSING` | Recognised text is being analysed |
| `ANSWERING` | Response text is being spoken via TTS |
| `FAREWELL` | Assistant says goodbye before shutting down |

### 2.2 State Transition Diagram

```
 ┌──────────────────────────────────────────────────────────────┐
 │                                                              │
 │   IDLE ──start──► GREETING ──greeted──► LISTENING           │
 │                                              │               │
 │                              ┌───────────────┤               │
 │                              │               │               │
 │                           "bye"         heard text           │
 │                              │               │               │
 │                              ▼               ▼               │
 │                          FAREWELL       PROCESSING           │
 │                              │               │               │
 │                         ◄────┘               ▼               │
 │                    (say goodbye)         ANSWERING           │
 │                              │          /        \           │
 │                    IDLE ◄────┘   continue?    "bye"?         │
 │                                      │             │         │
 │                                  LISTENING    FAREWELL       │
 │                                                    │         │
 │                                              IDLE ◄┘         │
 └──────────────────────────────────────────────────────────────┘
```

### 2.3 Transition Table

| From State | Allowed Next States |
|------------|---------------------|
| IDLE | GREETING |
| GREETING | LISTENING |
| LISTENING | PROCESSING, FAREWELL |
| PROCESSING | ANSWERING |
| ANSWERING | LISTENING, FAREWELL |
| FAREWELL | IDLE |

---

## 3. Knowledge Base – 3 Questions & Answers

| # | User says (keywords) | Assistant responds |
|---|----------------------|--------------------|
| Q1 | "What is your name?" / "Who are you?" / "Introduce yourself" | "My name is Aria – your personal voice assistant. Nice to meet you!" |
| Q2 | "What time is it?" / "What day is today?" / "Tell me the date" | Current time **or** current date (dynamic, computed at runtime) |
| Q3 | "How are you?" / "How do you feel?" / "Are you ok?" | "I'm doing great, thank you for asking! Ready to help you." |

If no keyword matches, the assistant says:  
*"I'm sorry, I didn't understand that. You can ask my name, the time, or how I'm doing."*

---

## 4. Module Description – `business_logic.py`

### Class: `BusinessLogic`

```
BusinessLogic
├── PRIVATE_NAME = "Yulia"         # Personalised greeting
├── state (property)               # Current State enum value
│
├── transition(new_state) → bool   # Move between states
├── get_greeting()        → str    # Returns the opening sentence
├── get_farewell()        → str    # Returns the closing sentence
└── process_input(text)   → (str, bool)
        ↳ Returns (response_text, should_farewell)
```

**Key design decisions:**

- **Enum-based states** (`State(Enum)`) make illegal states unrepresentable.
- **Centralised transition table** (`TRANSITIONS` dict) means adding a new state requires editing only one place.
- **Knowledge base as a list of dicts** makes adding Q&A pairs trivial without changing BL logic.
- **Dynamic responses** – Q2 calls a lambda at runtime so the time/date is always current.

---

## 5. Application Architecture – `app.py`

```
app.py
│
├── init_tts()           – creates pyttsx3 engine, prefers female voice
├── speak(engine, text)  – prints + vocalises a response
├── listen(rec, mic)     – records one utterance, returns recognised text or None
│
└── main()
        IDLE → GREETING  ── speak greeting
        GREETING → LISTENING
        loop:
            listen()
            if None → retry (max 3 consecutive failures → farewell)
            LISTENING → PROCESSING → ANSWERING
            if farewell keyword → FAREWELL → speak farewell → IDLE
            else → speak response → LISTENING
```

---

## 6. How to Run

### Install dependencies
```bash
pip install -r requirements.txt
```

> **Windows note:** `pyaudio` sometimes requires a pre-built wheel:  
> `pip install pipwin && pipwin install pyaudio`

### Run the app
```bash
python app.py
```

### Sample session

```
  Aria: Hello Yulia! I'm Aria, your voice assistant. You can ask me about
        my name, the time, or how I'm doing. Say 'bye' to finish.

  [Listening…]
  You said: "what is your name"
  Aria: My name is Aria – your personal voice assistant. Nice to meet you!

  [Listening…]
  You said: "what time is it"
  Aria: The current time is 14:35.

  [Listening…]
  You said: "how are you"
  Aria: I'm doing great, thank you for asking! Ready to help you.

  [Listening…]
  You said: "bye"
  Aria: Goodbye Yulia! Have a wonderful day!
```

---

## 7. Project File Structure

```
speech_app/
├── app.py                    ← Main entry point (STT + TTS + BL integration)
├── business_logic.py         ← BL state machine module
├── requirements.txt          ← Python package dependencies
└── Assignment4_Documentation.md  ← This document
```

---

## 8. Summary

The project demonstrates a clean separation of concerns:

- **STT layer** (`SpeechRecognition`) handles audio capture and transcription.
- **TTS layer** (`pyttsx3`) handles audio synthesis.
- **BL layer** (`BusinessLogic`) owns all conversational logic, state, and knowledge – completely independent of audio hardware.

The state machine ensures the assistant always behaves predictably: it will never try to process input before greeting the user, and it will always say goodbye before exiting.
