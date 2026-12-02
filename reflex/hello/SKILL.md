---
skill: reflex:hello
name: Reflex hello
perks: [emit]
---

# reflex:hello — governed, effect-free Reflex greeting

`emit` executes Reflex's exact versioned LPP hello-world blueprint in the Cyberware node's confined workspace. It writes a greeting, reads back those bytes, then requires LPP's OBSERVE transition to complete. The source `reflex_blueprint.json` is a byte-for-byte copy of Reflex `spec/hello-world.blueprint.json`, pinned by this skill's authenticity index. The agent-side Reflex caller independently runs the installed Rust CLI before claiming this perk; Cyberware alone governs and records the delegated step.

Requires the node's trusted LPP Python runtime. `CUE` must be `hello_world`; a wrong cue/refusal never completes a step. The only outputs are `greeting.txt` and `hello_receipt.json` in the confined run's record store. No Salt state, external target, credential, or action grant is involved. A monitor run attests Cyberware's step result, not the caller's Rust process or a downstream effect. Check the signed run ledger and both output checks; do not infer successful execution from a catalog entry.

| perk | input | output | destructive |
|---|---|---|---|
| `emit` | `CUE` | `greeting.txt`, `hello_receipt.json` | no |
