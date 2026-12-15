"""The ways of calling a model (T-009). Each module has the same three functions:

  version() -> str
      what is being called, for the record and for the refusal to go on when it changes;
  call(model, effort, system, prompt, state, usage_mode) -> (answer, state)
      one call. `state` is `{"cell": key}` for the first call of a conversation, where key names the
      cell (`task/language/sample`, or `calibration/...`), and after that what the previous call
      returned: the conversation so far. `answer` is a dict with `text`, `usage` (of
      this call alone: `input`, `cache_write`, `cache_read`, `output`, `cost_usd`), `model` (as the
      provider reported it), `seconds` and `raw` (the object returned, as it came);
  ProviderError
      raised when a call fails; the runner stops at it and throws the cell away.

`usage_mode` is what the calibration found: "per call", or "running total", in which case the
provider subtracts the previous call's figures.
"""
