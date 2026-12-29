"""Scoring checks with the real models. Run from backend/: python3 -m evaluation.test_scoring

Correct answers must not be penalised. Contradictions are only expected to be
caught most of the time. The 0.9 threshold was set using these cases, so add new
ones before trusting it further.
"""
from evaluation.evaluator import evaluate
from evaluation.scorer import detect_contradiction

# question, reference, correct answers, contradicting answers
CASES = [
    ("What is a foreign key?", "A foreign key links a row in one table to the primary key of another table.",
     ["It's a column that points to the primary key in a different table."],
     ["A foreign key has nothing to do with other tables."]),
    ("What is a Python dictionary?", "A dictionary stores data as key-value pairs and each key is unique.",
     ["You look up values by their key, and keys can't repeat."],
     ["A dictionary can have the same key many times."]),
    ("What does the finally block do in Java?", "The finally block always runs after try and catch, whether or not an exception is thrown.",
     ["Code in there executes no matter what, so it's good for closing files."],
     ["The finally block only runs when there is an exception."]),
    ("What is the difference between inline and block elements in CSS?", "Block elements start on a new line and take the full width, while inline elements only take the space they need.",
     ["Block ones fill the row and break the line, inline ones sit next to each other."],
     ["Inline elements take the full width and block elements do not start on a new line."]),
    ("What is middleware in Express?", "Middleware functions run between the request and the response and can modify both.",
     ["Functions that get req, res and next, and run before the final handler."],
     ["Middleware runs only after the response has been sent and cannot change anything."]),
    ("What is overfitting?", "Overfitting is when a model learns the training data too closely and performs poorly on new data.",
     ["The model memorises the training set, so its test accuracy is bad."],
     ["Overfitting means the model performs well on new data."]),
    ("What is a git branch?", "A branch is a separate line of development that lets you work without affecting the main code.",
     ["You can try a feature on your own copy of the history and merge it later."],
     ["Changes on a branch immediately change the main code."]),
    ("Are JavaScript strings mutable?", "Strings in JavaScript are immutable, so methods return a new string.",
     ["No, you can't change them in place, you always get a new one back."],
     ["Yes, you can change a character of a string in place."]),
    ("What is a queue?", "A queue is a data structure that follows first in, first out order.",
     ["The first item you add is the first one to come out, like a line at a shop."],
     ["In a queue the last item added comes out first."]),
    ("What is a Docker image?", "An image is a read-only template used to create containers.",
     ["It's the blueprint, and containers are running instances of it."],
     ["An image is a running process that you can write to."]),
]


def main():
    failed = 0

    def check(name, ok, detail=""):
        nonlocal failed
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")

    caught = 0
    for question, ref, correct, contradicting in CASES:
        for answer in correct + ["I don't know."]:
            flagged, score = detect_contradiction(question, ref, answer)
            check(f"not penalised: {answer[:55]}", not flagged, f"({score:.2f})")
        for answer in contradicting:
            flagged, score = detect_contradiction(question, ref, answer)
            caught += flagged
            print(f"{'caught' if flagged else 'missed'}  {answer[:60]}  ({score:.2f})")
    check("catches at least half of the contradictions", caught >= len(CASES) / 2, f"({caught}/{len(CASES)})")

    question, ref, correct, contradicting = CASES[1]

    def score(answer):
        return evaluate({"question": question, "user_answer": answer, "reference_answer": ref,
                         "keywords": ["dictionary", "key", "value", "unique"]})["score"]["overall"]

    perfect, right, wrong = score(ref), score(correct[0]), score(contradicting[0])
    check("a perfect answer scores 10", perfect >= 9.9, f"({perfect})")
    print(f"right answer {right}, contradicting answer {wrong}")
    print("all passed" if not failed else f"{failed} failed")
    return failed


if __name__ == "__main__":
    raise SystemExit(main())
