# Scenarios
One YAML per scenario. Any value can be random, drawn once per run from the seed:
`{uniform: [lo, hi]}`, `{normal: [mu, sd]}`, `{loguniform: [lo, hi]}`, `{randint: [lo, hi]}`, `{choice: [...]}`.
See `helmet_sim/engine.py` for phase types and impact fields. Amplitude/duration ranges are typical
literature values for helmeted head impacts (e.g. Rowson & Duma field data, helmet standard drop
tests); verify the exact sources before citing.
