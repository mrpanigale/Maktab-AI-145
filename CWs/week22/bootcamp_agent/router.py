"""rule based router"""

def decide_next_action(message: str) -> tuple[str, str]:

    text = message.lower().strip()

    if not text:
        return "ask_clarification", "Empty message"

    negative_keywords = [
        "do not remember",
        "don't remember",
        "do not save",
        "don't save",
        "ذخیره نکن",
        "به خاطر نسپار"
    ]

    if any(word in text for word in negative_keywords):
        return "respond", "No memory request"

    handoff_keywords = [
        "human",
        "support agent",
        "talk to a person",
        "operator",
        "legal complaint",
        "پشتیبان انسانی",
        "اپراتور",
        "شکایت حقوقی"
    ]

    if any(word in text for word in handoff_keywords):
        return "handoff_to_human", "Human assistance required"

    retrieve_keywords = [
        "what did i tell you",
        "what did i say before",
        "do you remember",
        "recall",
        "قبلا چی گفتم",
        "یادت هست"
    ]

    if any(word in text for word in retrieve_keywords):
        return "retrieve_memory", "Memory retrieval request"

    save_keywords = [
        "remember that",
        "remember my",
        "save this",
        "store this",
        "یادت باشه",
        "ذخیره کن",
        "به خاطر بسپار"
    ]

    if any(word in text for word in save_keywords):
        return "save_memory", "Explicit memory request"

    return "respond", "Normal conversation"
