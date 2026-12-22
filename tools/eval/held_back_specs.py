"""The decisions of build_tasks.py for the HELD-BACK tasks.

DO NOT OPEN THIS FILE in a session that works on the language: it holds signatures and pieces of the
statements of tasks that stay closed (AGENTS.md, "The held-back tasks stay closed").
"""
from task_spec import FLOATS, NOTE_FENCES, fn  # noqa: F401

SPECS = [
    {"id": "food-chain", "set": "held-back", "family": "text",
     "function": fn("recite", [("start_verse", "int"), ("end_verse", "int")], "list<str>"),
     "remove": ["While you could copy/paste the lyrics, or read them from a file, this problem is much more "
                "interesting if you approach it algorithmically.\n"]},
    {"id": "scrabble-score", "set": "held-back", "family": "text",
     "function": fn("score", [("word", "str")], "int")},
    {"id": "word-search", "set": "held-back", "family": "text",
     "function": fn("search", [("grid", "list<str>"), ("words_to_search_for", "list<str>")], "map<str, option<Location>>",
                    records={"Location": [("start", "Point"), ("end", "Point")],
                             "Point": [("column", "int"), ("row", "int")]}),
     "remove": ["For example:\n\n```text\njefblpepre\ncamdcimgtc\noivokprjsm\npbwasqroua\nrixilelhrs\nwolcqlirpc\n"
                "screeaumgr\nalxhpburyi\njalaycalmp\nclojurermt\n```\n\nThere are several programming languages hidden "
                "in the above square.\n"]},
    {"id": "two-bucket", "set": "held-back", "family": "numbers",
     "function": fn("measure", [("bucket_one", "int"), ("bucket_two", "int"), ("goal", "int"), ("start_bucket", "str")],
                    "Measure", fails=True,
                    records={"Measure": [("moves", "int"), ("goal_bucket", "str"), ("other_bucket", "int")]})},
    {"id": "resistor-color-tolerance", "set": "held-back", "family": "numbers",
     "function": fn("label_decoder", [("colors", "list<str>")], "Label",
                    records={"Label": [("value", "float"), ("unit", "str"), ("tolerance", "option<str>")]}),
     "compare": FLOATS,
     "remove": ["In [`Resistor Color Trio`][resistor-color-trio-exercise] you decoded the first three color bands.\n",
                "\n[resistor-color-trio-exercise]: https://exercism.org/tracks/python/exercises/resistor-color-trio\n"]},
    {"id": "prism", "set": "held-back", "family": "numbers",
     "function": fn("find_sequence", [("start", "Start"), ("prisms", "list<Prism>")], "Hits",
                    records={"Start": [("x", "float"), ("y", "float"), ("angle", "float")],
                             "Prism": [("id", "int"), ("x", "float"), ("y", "float"), ("angle", "float")],
                             "Hits": [("sequence", "list<int>")]})},
    {"id": "poker", "set": "held-back", "family": "collections",
     "function": fn("best_hands", [("hands", "list<str>")], "list<str>"),
     "compare": {"any_order": True}},
    {"id": "flower-field", "set": "held-back", "family": "collections",
     "function": fn("annotate", [("garden", "list<str>")], "list<str>")},
    {"id": "game-of-life", "set": "held-back", "family": "collections",
     "function": fn("tick", [("matrix", "list<list<int>>")], "list<list<int>>")},
]
