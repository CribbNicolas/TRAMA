"""The ways of calling a model (T-009). Each module has the same three functions:

  version() -> str
      what is being called, for the record and for the refusal to go on when it changes;
  call(model, effort, system, prompt, state, usage_mode, cost_mode) -> (answer, state)
      one call. `state` is `{"cell": key}` for the first call of a conversation, where key names the
      cell (`task/language/sample`, or `calibration/...`), and after that what the previous call
      returned: the conversation so far. `answer` is a dict with `text`, `usage` (of
      this call alone: `input`, `cache_write`, `cache_read`, `output`, `cost_usd`), `model` (as the
      provider reported it), `seconds` and `raw` (the object returned, as it came);
  ProviderError(message, usage=None, raw=None)
      raised when a call fails, with what is known of its usage; the runner records the call, stops,
      and throws the cell away.

`usage_mode` and `cost_mode` are what the calibration found for tokens and for cost: "per call", or
"running total", in which case the provider subtracts the previous call's figures.
"""


def per_call(total: dict, state: dict, usage_mode: str, cost_mode: str) -> dict:
    """This call's usage from the figures reported, `total`, given the previous call's in `state`."""
    usage = dict(total)
    before = state.get("total")
    if before:
        if usage_mode == "running total":
            usage.update({k: total[k] - before[k] for k in total if k != "cost_usd"})
        if cost_mode == "running total":
            usage["cost_usd"] = round(total["cost_usd"] - before["cost_usd"], 6)
    return usage
