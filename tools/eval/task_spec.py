"""What the decisions per task are written with, shared by build_tasks.py and held_back_specs.py."""

FLOATS = {"float_tolerance": 1e-9}

NOTE_FENCES = ["~~~~exercism/note\n", "\n~~~~\n"]


def fn(name, params, result, fails=False, records=None):
    return {"name": name, "params": [{"name": n, "type": t} for n, t in params], "result": result,
            "fails": fails, "records": {k: [{"name": n, "type": t} for n, t in v] for k, v in (records or {}).items()}}
