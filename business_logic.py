"""
Business Logic (BL) Module for Speech Recognition App
Assignment #4 – BL State Machine
"""

from enum import Enum, auto
from datetime import datetime


class State(Enum):
    IDLE = auto()
    GREETING = auto()
    LISTENING = auto()
    PROCESSING = auto()
    ANSWERING = auto()
    FAREWELL = auto()


# State machine transition table
TRANSITIONS: dict[State, list[State]] = {
    State.IDLE:       [State.GREETING],
    State.GREETING:   [State.LISTENING],
    State.LISTENING:  [State.PROCESSING, State.FAREWELL],
    State.PROCESSING: [State.ANSWERING],
    State.ANSWERING:  [State.LISTENING, State.FAREWELL],
    State.FAREWELL:   [State.IDLE],
}

# ── Knowledge base: 3 question/answer pairs ─────────────────────────────────

def _time_response() -> str:
    return f"The current time is {datetime.now().strftime('%H:%M')}."

def _date_response() -> str:
    return f"Today is {datetime.now().strftime('%A, %B %d, %Y')}."

KNOWLEDGE_BASE = [
    {
        # Q1 – identity inquiry
        "keywords": ["name", "who are you", "what are you", "introduce yourself"],
        "response": "My name is Aria – your personal voice assistant. Nice to meet you!",
    },
    {
        # Q2 – time / date inquiry (dynamic response)
        "keywords": ["time", "what time", "date", "what day", "today"],
        "response": lambda text: _time_response() if "time" in text else _date_response(),
    },
    {
        # Q3 – well-being / status inquiry
        "keywords": ["how are you", "how do you feel", "are you ok", "feeling"],
        "response": "I'm doing great, thank you for asking! Ready to help you.",
    },
]

FAREWELL_KEYWORDS = {"bye", "goodbye", "exit", "quit", "stop", "see you"}


class BusinessLogic:
    """
    State-machine-based business logic for the speech assistant.

    States
    ------
    IDLE → GREETING → LISTENING ←→ PROCESSING → ANSWERING
                          ↓                           ↓
                       FAREWELL ←─────────────────────┘
                          ↓
                        IDLE
    """

    PRIVATE_NAME = "Yulia"       # personalised greeting name

    def __init__(self):
        self._state = State.IDLE

    # ── State access ─────────────────────────────────────────────────────────

    @property
    def state(self) -> State:
        return self._state

    # ── Transitions ──────────────────────────────────────────────────────────

    def transition(self, new_state: State) -> bool:
        """Move to new_state if the transition is valid. Returns success flag."""
        if new_state in TRANSITIONS[self._state]:
            print(f"[BL] {self._state.name} → {new_state.name}")
            self._state = new_state
            return True
        print(f"[BL] Invalid transition: {self._state.name} → {new_state.name}")
        return False

    # ── Response generators ──────────────────────────────────────────────────

    def get_greeting(self) -> str:
        return (
            f"Hello {self.PRIVATE_NAME}! I'm Aria, your voice assistant. "
            "You can ask me about my name, the time, or how I'm doing. "
            "Say 'bye' whenever you want to finish."
        )

    def get_farewell(self) -> str:
        return f"Goodbye {self.PRIVATE_NAME}! Have a wonderful day!"

    def process_input(self, text: str) -> tuple[str, bool]:
        """
        Analyse recognised text and return (response_text, should_farewell).

        Parameters
        ----------
        text : str
            Raw text from the STT engine.

        Returns
        -------
        response   : str   – text to be spoken back to the user
        farewell   : bool  – True when the session should end
        """
        normalised = text.lower().strip()

        # Check for exit intent
        if any(kw in normalised for kw in FAREWELL_KEYWORDS):
            return "", True

        # Match against knowledge base
        for entry in KNOWLEDGE_BASE:
            if any(kw in normalised for kw in entry["keywords"]):
                resp = entry["response"]
                return (resp(normalised) if callable(resp) else resp), False

        # Fallback
        return (
            "I'm sorry, I didn't understand that. "
            "You can ask my name, the time, or how I'm doing.",
            False,
        )
