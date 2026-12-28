# RTG-Bench mini

Local development candidate. Python 3.10+, standard library only. No installation, model, network, API key or GPU required. Redistribution has not been cleared. This synthetic example checks the scoring procedure. It does not reproduce historical model scores or game outcomes.

Run from this directory with Python 3.10.

    python -I -B -S run.py
    python -I -B -S run.py --json
    python -I -B -S run.py --mode measured
    python -I -B -S tests/test_mini.py
    python -I -B -S examples/callback.py

## Expected replay

|Policy|Valid / 24|Exact / 24|Timely under 100 ms / 24|Complete / 8|Flips / valid pairs|
|---|---:|---:|---:|---:|---:|
|fixed_or|24|8|4|0|0/12|
|seen_only|12|12|6|4|undefined (0 pairs)|
|fallback|24|16|8|4|8/12|
|dictionary|24|24|12|8|0/12|

Each layout has three operators and two wording families. The fixed policy always chooses OR. The seen-only parser abstains on rewrites. Fallback supplies OR on unknown wording. The dictionary knows every phrase in advance and serves as a scoring check. No learning occurs. Each of the four layouts has a fixed artificial latency of 49, 99, 100 or 149 ms for all policies. The replay verifies every output field against fixtures/evaluator/expected.json. At 100 ms exactly, even a correct answer is late.

## Protocol

The public deck has only opaque IDs and text. A trusted callback sees one string and selects AND, OR or XOR for the named input pair. The host supplies the fixed outer inversion when the third field is active. Bits a through h of state s run from least to most significant. Reference bit s encodes the required result on that state. Exact means agreement on all 256 states. This tests operator selection with a known layout, not unrestricted parsing. Answers are separate local files. Callbacks run in process and are not sandboxed against deliberate access.

Measured mode times one synchronous callback plus output normalization with perf_counter_ns, excluding fixture reads, model loading and scoring. It does not interrupt slow calls. Replay replaces measured durations for scoring only. Neither mode uses the game's 20 ms tick. Timely counts require exactness and elapsed time strictly below the budget. Latency keys 50, 95 and 99 denote nearest-rank percentiles in nanoseconds over dispatched items including abstentions. A missing record gets no credit or latency. Invalid callback output becomes an abstention. Duplicate or malformed event records raise an error. Callback exceptions stop the run.

Each family has 12 items. Loss in percentage points equals 100 times the seen minus rewrite exact rate. A complete triplet requires all three operators correct for a layout and family. A pair requires both outputs valid for the same reference function. Report flip count with pair coverage. Zero valid pairs give no consistency estimate.

To integrate a trusted model, replace generate in examples/callback.py. Load it before collection and return only the operator string or None. The supplied example is a CPU stub. For separate scoring, call rtg.core.score(events) with records containing id, op and elapsed_ns. Use lowercase operators or null and nonnegative integer nanoseconds. Save no secrets in code or outputs.
