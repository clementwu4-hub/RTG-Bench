# RTG-Bench · v0.1.0-dev.1

**A correct rule can miss its deadline. A wrong rule can still win a play.** Explore both effects with a small Boolean rule scorer and a simulated 2v2 capture game.

Prepared by Junming Wu. Local development preview. The repository candidate has no attached license yet.

## Run in under a minute

Use Python 3.10. No packages, downloads, credentials or GPU are needed. Extract the entire folder before starting. On Windows, double-click **run.cmd** and choose an option. Alternatively, run the following from this directory.

    python -I -B -S start.py results
    python -I -B -S start.py play
    python -I -B -S start.py check

The first command prints the scoring fixture and 12 simulated matches. The second opens the game and requires Tk and a desktop. Press Space to start or pause, Esc to exit. The third runs 16 headless tests. Use `python -I -B -S verify.py --ui` for the extra hidden-window test. You can also run `python -I -B -S start.py` for the menu.

## Try two comparisons

1. In the [mini benchmark](mini/README.md), compare exact and timely results. The complete dictionary solves all 24 items, but only 12 meet the strict 100 ms deadline under the synthetic replay. Run `python -I -B -S mini/run.py --mode measured --json` for actual callback times on your machine.
2. In [Relay Field](arena/README.md), choose the hybrid policy (混合), set blue delay to 80 ms, and run scenario 35. Reset the same scenario (同种子重置), change to 300 ms and repeat. Red uses a 20 ms script. The two simulated scores are 17–13 and 6–21. Changing the delay can change later encounters.

The mini benchmark uses continuous time. The arena rounds up to a 20 ms step. A correct 99 ms reply meets a 100 ms budget in the first setting and misses in the second.

## Scope

These examples demonstrate measurement mechanics. They contain no LLM weights, participant records or historical GPU logs. The arena uses scripted decisions and modeled delays. The [callback](mini/examples/callback.py) accepts a trusted local generator. It is not a sandbox. Results from this demo do not reproduce the paper's model or game effect sizes.

The verifier checks the clean snapshot, ignoring only root Git metadata. Work outside the extracted copy for modifications. A local hash detects drift but cannot authenticate a download. Use -B to avoid writing bytecode.
