# Flagsmith Rollout Check

A release owner can check who would see a new feature before promoting its configuration. The CLI replays an offline Flagsmith environment document against a set of rollout expectations. The official Flagsmith SDK evaluates flags and targeting rules. Reviewers can run the check in CI and decide whether to release the configuration.

## Run the demo

With [uv](https://docs.astral.sh/uv/), run these commands from the project directory.

```sh
uv run check.py demo/ready.json demo/expectations.json
uv run check.py demo/regression.json demo/expectations.json
```

The first snapshot passes. The second has accidentally enabled the new checkout by default, so anonymous shoppers and shoppers outside the beta cohort fail their expectations. The demo uses fictional identities and environment documents. The evaluation runs locally.

## Check your rollout

1. Export a Flagsmith environment document. See [offline evaluation in the Flagsmith SDK docs](https://docs.flagsmith.com/integrating-with-flagsmith/sdks/server-side#offline-mode).
2. Copy `demo/expectations.json` and put your deployment expectations in it. Each row needs a `name`, a `flag` and a Boolean `enabled`. Include an `identity` and optional `traits` for a targeted case. Omit `identity` to check anonymous defaults. Include `value` if the flag's remote configuration matters.
3. Run `uv run check.py snapshot.json expectations.json`. Exit status 0 means all checks passed, 1 means there was a mismatch or missing flag, and 2 means the check could not run.

Use synthetic identities when checking targeting. Keep environment documents with real targeting rules or identity overrides private. Each result describes the exported snapshot at the time it was taken.
