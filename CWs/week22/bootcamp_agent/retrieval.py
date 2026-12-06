"""Functions for comparing memory texts."""

import math
import re


def token_counts(text: str) -> dict[str, int]:
    words = re.findall(r"\w+", text.lower())

    counts = {}

    for word in words:
        if word in counts:
            counts[word] += 1
        else:
            counts[word] = 1

    return counts


def cosine_similarity(left: dict, right: dict) -> float:
    dot_product = 0

    for word in left:
        if word in right:
            dot_product += left[word] * right[word]

    left_sum = 0

    for count in left.values():
        left_sum += count * count

    right_sum = 0

    for count in right.values():
        right_sum += count * count

    left_norm = math.sqrt(left_sum)
    right_norm = math.sqrt(right_sum)

    if left_norm == 0 or right_norm == 0:
        return 0.0

    similarity = dot_product / (left_norm * right_norm)

    return similarity


def normalize_query(query: str) -> str:
    synonyms = {
        "brief": "concise",
        "short": "concise",
        "replies": "answers",
        "reply": "answer",
    }

    words = re.findall(r"\w+", query.lower())
    normalized_words = []

    for word in words:
        normalized_words.append(synonyms.get(word, word))

    return " ".join(normalized_words)


if __name__ == "__main__":
    text_a = "concise answers"
    text_b = "concise answers"

    vector_a = token_counts(text_a)
    vector_b = token_counts(text_b)

    print(vector_a)
    print(vector_b)
    print(cosine_similarity(vector_a, vector_b))
