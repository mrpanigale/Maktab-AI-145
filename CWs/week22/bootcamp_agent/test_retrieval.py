from memory import MemoryStore
from retrieval import normalize_query


store = MemoryStore()

memory_1 = store.add("I prefer concise answers.", "mina", "bootcamp")
memory_2 = store.add("I prefer Python.", "mina", "bootcamp")
memory_3 = store.add("I like visual examples.", "mina", "bootcamp")

store.add("I prefer brief replies.", "ali", "bootcamp")
store.add("My private database notes.", "mina", "bootcamp", sensitivity="high")
store.add("I prefer brief replies.", "mina", "academy")


queries = [
    ("concise answers", memory_1["id"]),
    ("brief replies", memory_1["id"]),
    ("Python", memory_2["id"]),
    ("visual examples", memory_3["id"]),
    ("database", None),
    ("football", None),
]


def evaluate(use_normalization: bool) -> None:
    true_positive = 0
    false_positive = 0
    false_negative = 0

    for query, expected_id in queries:
        search_query = query

        if use_normalization:
            search_query = normalize_query(query)

        results = store.search(search_query, "mina", "bootcamp")
        result_ids = [result["id"] for result in results]

        if expected_id is not None and expected_id in result_ids:
            true_positive += 1

        if expected_id is not None and expected_id not in result_ids:
            false_negative += 1

        for result_id in result_ids:
            if result_id != expected_id:
                false_positive += 1

        print(f"{query}: {result_ids}")

    precision_denominator = true_positive + false_positive
    recall_denominator = true_positive + false_negative

    precision = true_positive / precision_denominator if precision_denominator else 0
    recall = true_positive / recall_denominator if recall_denominator else 0

    print(f"TP: {true_positive}")
    print(f"FP: {false_positive}")
    print(f"FN: {false_negative}")
    print(f"Precision: {precision:.2f}")
    print(f"Recall: {recall:.2f}")


print("Before normalization:")
evaluate(use_normalization=False)

print("\nAfter normalization:")
evaluate(use_normalization=True)
