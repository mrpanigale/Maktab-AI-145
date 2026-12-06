"""memory unit"""
from collections import deque

from datetime import datetime , timezone
from retrieval import token_counts, cosine_similarity
from uuid import uuid4

class ConversationMemory:
    def __init__(self,max_messages= 6):
        self.messages = deque(maxlen=max_messages)


    def add(self,role,content):
        self.messages.append({
            "role":role,
            "content":content

        })



    def recent(self):
        return list(self.messages)


    def last_assistant_message(self):

        for message in reversed(self.messages):
            if message["role"]== "assistant":
                return message["content"]

        return None

    def clear(self):
        self.messages.clear()


class MemoryStore:
    def __init__(self):
        self.memories = []

    def add (
        self,
        text,
        user_id,
        tenant,
        kind="preference",
        sensitivity="normal",
        source=None,
        policy_version="v1"
    ):
        record = {
            "id":str(uuid4()),
            "text":text,
            "metadata":{
                "user_id": user_id,
                "tenant": tenant,
                "kind": kind,
                "sensitivity": sensitivity,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "source": source,
                "policy_version": policy_version
            }
        }

        vector = token_counts(text)
        record["vector"] = vector

        self.memories.append(record)

        return record

    def delete(self,memory_id,user_id,tenant):
        for memory in self.memories:
            metadata = memory["metadata"]

            if (
                memory["id"] == memory_id
                and metadata["user_id"] == user_id
                and metadata["tenant"] == tenant
                and metadata["sensitivity"] == "normal"
            ):
                self.memories.remove(memory)
                return True
            
        return False

    def search(self, query, user_id, tenant):
        results = []

        query = query.strip()

        if not query:
            return results

        query_vector = token_counts(query)

        for memory in self.memories:
            metadata = memory["metadata"]

            if metadata["user_id"] != user_id:
                continue

            if metadata["tenant"] != tenant:
                continue

            if metadata["sensitivity"] != "normal":
                continue

            if "vector" not in memory:
                memory["vector"] = token_counts(memory["text"])

            memory_vector = memory["vector"]

            similarity = cosine_similarity(
                query_vector,
                memory_vector
            )

            if similarity >= 0.3:
                result = {
                    "id": memory["id"],
                    "text": memory["text"],
                    "metadata": memory["metadata"],
                    "similarity": similarity
                }

                results.append(result)

        results.sort(
            key=lambda result: result["similarity"],
            reverse=True
        )

        return results[:3]


    def list_memories(self, user_id, tenant):

        return [
            memory
            for memory in self.memories

            if (
                memory["metadata"]["user_id"] == user_id
                and memory["metadata"]["tenant"] == tenant
                and memory["metadata"]["sensitivity"] == "normal"
            )
        ] 



def extract_query(message: str) -> str | None:

    import re

    patterns = [
        r"about\s+(.+?)[?.!]*$",
        r"درباره\s+(.+?)[؟?.!]*$"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            message.strip(),
            flags=re.IGNORECASE
        )

        if match:
            query = match.group(1).strip()

            if query:
                return query

    return None

if __name__ == "__main__":
    memory = ConversationMemory(max_messages=6)

    memory.add("user", "Hello")
    memory.add("assistant", "Hi!")

    memory.add("user", "What is Python?")
    memory.add("assistant", "Python is a programming language.")


    memory.add("user","what was my last question about?")

    
    print(memory.recent())

    print(memory.last_assistant_message())

    memory.clear()

    print(memory.recent())

    store = MemoryStore()

    store.add(
        text="I prefer Python.",
        user_id="mina",
        tenant="bootcamp"
    )

    results = store.search(
        query="Python",
        user_id="mina",
        tenant="bootcamp"
    )

    print("Search results:")
    for result in results:
        print(result["text"])
        print(result["similarity"])
