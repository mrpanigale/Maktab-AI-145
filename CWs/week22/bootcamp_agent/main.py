"""Main Application"""

from retrieval import normalize_query
from memory import ConversationMemory, MemoryStore, extract_query
from chatbot import get_response
from router import decide_next_action
from policy import MemoryPolicy

from uuid import uuid4


def main(user_id="mina", tenant="bootcamp", store=None):

    # User configuration
    USER_ID = user_id
    TENANT = tenant

    # Shared long-term memory
    if store is None:
        store = MemoryStore()

    # Policy
    policy = MemoryPolicy()

    # Short-term memory
    memory = ConversationMemory(max_messages=6)

    session_id = str(uuid4())

    print("Bootcamp Assistant Started")

    while True:

        user_input = input("You: ").strip()

        # Exit
        if user_input == "/exit":
            print("Goodbye")
            break

        # New session
        if user_input == "/new":

            memory.clear()
            session_id = str(uuid4())

            print("Agent: New session started.")
            continue

        # Show memories
        if user_input == "/memories":

            memories = store.list_memories(
                USER_ID,
                TENANT
            )

            if not memories:
                print("Agent: No memories found.")
                continue

            for item in memories:
                print(f"{item['id']} | {item['text']}")

            continue

        # Delete memory
        if user_input == "/forget":
            print("Agent: Please provide a memory ID.")
            continue

        if user_input.startswith("/forget "):

            memory_id = user_input.split(maxsplit=1)[1]

            deleted = store.delete(
                memory_id,
                USER_ID,
                TENANT
            )

            if deleted:
                print("Agent: Memory deleted.")
            else:
                print("Agent: Memory not found or access denied.")

            continue

        # Router
        decision, reason = decide_next_action(user_input)

        # Save memory
        if decision == "save_memory":

            allowed, reason = policy.evaluate(user_input)

            if not allowed:
                print(f"Agent: Memory rejected. Reason: {reason}")
                continue

            clean_text = policy.sanitize(user_input)
            
            if clean_text is None:
                print("Agent: Memory rejected.")
                continue

            record = store.add(
                text=clean_text,
                user_id=USER_ID,
                tenant=TENANT,
                source=session_id
            )

            print("Agent: Memory saved.")
            continue

        # Retrieve memory
        elif decision == "retrieve_memory":

            query = extract_query(user_input)

            if not query:
                print("Agent: Could you specify the topic?")
                continue

            query = normalize_query(query)

            results = store.search(
                query,
                USER_ID,
                TENANT
            )

            if results:
                print(f"Agent: {results[0]['text']}")
            else:
                print("Agent: I don't have a matching memory.")

            continue

        # Handoff
        elif decision == "handoff_to_human":

            print("Agent: This request requires human assistance.")
            continue

        # Clarification
        elif decision == "ask_clarification":

            print("Agent: Could you clarify your request?")
            continue

        # Normal conversation
        response = get_response(user_input, memory)

        print(f"Agent: {response}")


if __name__ == "__main__":
    main(user_id=input("user_id: "))
