#!/usr/bin/env python3
"""Regression cases for the correction, rule and go-ahead detectors. Run after touching CORRECTION,
NOT_CORRECTION, TAUGHT, NOT_TAUGHT or GO_AHEAD.

Every case here is a real `next_prompt` from the transcripts.
"""
import importlib.util
import os
import sys

spec = importlib.util.spec_from_file_location(
    "extract", os.path.join(os.path.dirname(__file__), "extract.py")
)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

CASES = [
    # Agreement and follow-up questions are not corrections.
    ("no issue on this one you're right.\nhowever i have this error", False),
    ("no dto change is needed for photobook controller ?", False),
    ("actually even better: the printing support of the flyer should be", False),
    ("explain 3. is it medium if a customer's photo are printed wrong ?", False),
    ("continue", False),
    ("open pr", False),
    # Real repairs.
    ("no back cover -> empty page", True),
    ("no i meant that behaviour must be the same as before", True),
    ("you are wrong, the orders table exists", True),
    ("no durations, all slots are 90 min", True),
    ("do the opposite, don't send flyers for test orders", True),
    ("wrong, update from master", True),
    ("should not be deleted from the api but from our db", True),
]

# A prompt that sets a standing rule for the agent, against prompts that only mention one.
TAUGHT_CASES = [
    ("no need to amend on this repo, squash merge is now unabled. remember to always push separate commits"
     " for fixes on this repo, no amend", True),
    ("all backend-picta-api prs you open must be opened as draft, remember this and fix the new ones", True),
    ("remember this: for sql query, you need to indicate the schema name before table name. ex: app.orders,"
     " not orders", True),
    ("when you write non select sql queries, always add a returning clause, with the relevant fields, or even *."
     " remember this", True),
    ("never use gray on charts; replace by white for \"neutral\" options", True),
    ("always reply when addressing pr comments, unless told otherwise", True),
    ("don't amend, push a commit on top. never amend on backend-picta-api unless told explicitely", True),
    ("prompt-review skill: any idea of how i could improve it ? for example should asking you to remember stuff"
     " to limit friction count ?", False),
    ("i have never used vercel, how does it work ? is it free ?", False),
    ("fix the ci, two checks never run on prs", False),
    ("did image classifier work at some point in the past ? was it always broken ?", False),
    ("spine size should always be actual spine size", False),
]

# A bare go-ahead grants nothing new; one that adds a condition or a choice is real input.
GO_AHEAD_CASES = [
    ("open pr", True),
    ("yes", True),
    ("go", True),
    ("carry on", True),
    ("do it", True),
    ("rebase and open pr", True),
    ("open pr, backend only", False),
    ("go for option 2", False),
    ("push branch, no pr yet", False),
    ("fix all", False),
    ("continue with the ios repo", False),
]


def main():
    bad = 0
    for text, want in CASES:
        got = m.corrects(text)
        if got != want:
            bad += 1
            print(f"FAIL correction want={want} got={got}: {text[:70]!r}")
    for text, want in TAUGHT_CASES:
        got = m.teaches(text)
        if got != want:
            bad += 1
            print(f"FAIL rule want={want} got={got}: {text[:70]!r}")
    for text, want in GO_AHEAD_CASES:
        got = bool(m.GO_AHEAD.match(text))
        if got != want:
            bad += 1
            print(f"FAIL go-ahead want={want} got={got}: {text[:70]!r}")
    total = len(CASES) + len(TAUGHT_CASES) + len(GO_AHEAD_CASES)
    print(f"{total - bad}/{total} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
