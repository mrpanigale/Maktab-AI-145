"""Simple rule-based chatbot."""

from policy import redact_sensitive


def get_response(message: str, memory) -> str:
    text = message.lower().strip()
    previous = memory.last_assistant_message()

    if "shorter" in text or "brief" in text:
        if previous:
            answer = previous.split(".")[0].strip() + "."
        else:
            answer = "What would you like me to shorten?"
    elif text in ("hello", "hi", "hello!", "hi!"):
        answer = "Hello! How can I help you?"
    elif "reset" in text and "password" in text:
        answer = "Open Settings. Go to Security and select Reset Password."
    elif "contact" in text and "support" in text:
        answer = "Please contact the bootcamp support team."
    elif text in ("thanks", "thank you", "thanks!", "thank you!"):
        answer = "You're welcome!"
    elif not text:
        answer = "Please enter a message."
    else:
        answer = "I don't know the answer to that question."

    memory.add("user", redact_sensitive(message))
    memory.add("assistant", answer)
    return answer
