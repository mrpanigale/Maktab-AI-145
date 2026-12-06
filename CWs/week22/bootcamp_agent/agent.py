from uuid import uuid4

from memory import ConversationMemory
from chatbot import get_response
from policy import MemoryPolicy
from router import decide_next_action
from memory import extract_query
from retrieval import normalize_query


class MemoryAwareAgent:
    def __init__(
        self,
        user_id,
        tenant,
        store,
        max_messages=6,
        max_steps=3
    ):
        self.policy = MemoryPolicy()

        self.user_id = user_id
        self.tenant = tenant
        self.store = store

        self.memory = ConversationMemory(max_messages)
        self.session_id = str(uuid4())
        self.max_steps = max_steps

    def respond(self, message):
        action, reason = decide_next_action(message)

        result = {
            "answer": "",
            "status": "COMPLETED",
            "retrieved_ids": [],
            "saved": None,
            "trace": []
        }

        if self.max_steps < 1:
            result["status"] = "STEP_LIMIT"
            return result

        if action == "ask_clarification":
            result["answer"] = "Could you clarify your request?"
            result["status"] = "NEEDS_CLARIFICATION"
            result["trace"].append({
                "action": action,
                "observation": reason
            })
            return result

        if action == "handoff_to_human":
            result["answer"] = "This request requires human assistance."
            result["status"] = "NEEDS_HUMAN"
            result["trace"].append({
                "action": action,
                "observation": reason
            })
            return result

        if action == "save_memory":
            allowed, reason = self.policy.evaluate(message)

            if allowed:
                text = self.policy.sanitize(message)

                self.store.add(
                    text=text,
                    user_id=self.user_id,
                    tenant=self.tenant,
                    source=self.session_id
                )

                result["saved"] = True
                observation = "Memory saved."
            else:
                result["saved"] = False
                observation = f"Memory rejected: {reason}"

            result["trace"].append({
                "action": action,
                "observation": observation
            })

            if self.max_steps < 2:
                result["status"] = "STEP_LIMIT"
                result["answer"] = observation
                return result

            result["answer"] = observation
            result["trace"].append({
                "action": "respond",
                "observation": "Response sent."
            })
            return result

        if action == "retrieve_memory":
            query = extract_query(message)

            if not query:
                result["answer"] = "Could you specify the topic?"
                result["status"] = "NEEDS_CLARIFICATION"
                result["trace"].append({
                    "action": "ask_clarification",
                    "observation": "No topic was provided."
                })
                return result

            results = self.store.search(query, self.user_id, self.tenant)

            result["trace"].append({
                "action": "retrieve_memory",
                "observation": f"Found {len(results)} matching memories."
            })

            if not results:
                normalized_query = normalize_query(query)

                if normalized_query != query.lower() and self.max_steps >= 3:
                    results = self.store.search(
                        normalized_query,
                        self.user_id,
                        self.tenant
                    )

                    result["trace"].append({
                        "action": "retrieve_memory",
                        "observation": f"Found {len(results)} matching memories."
                    })

            result["retrieved_ids"] = [item["id"] for item in results]

            if len(result["trace"]) >= self.max_steps:
                result["status"] = "STEP_LIMIT"
                result["answer"] = "Step limit reached after retrieval."
                return result

            if results:
                result["answer"] = results[0]["text"]
            else:
                result["answer"] = "I don't have a matching memory."

            result["trace"].append({
                "action": "respond",
                "observation": "Response sent."
            })
            return result




if __name__ == "__main__":
    from memory import MemoryStore

    store = MemoryStore()
    agent = MemoryAwareAgent("mina", "bootcamp", store)

    print(agent.respond("Hello"))
    print(agent.respond("Remember that I prefer Python."))
    print(agent.respond("Remember my password: 12345."))
    print(agent.respond(""))
    print(agent.respond("I need to report a legal complaint."))

    print(agent.respond("Remember that I prefer concise answers."))
    print(agent.respond("What did I say before about brief replies?"))
