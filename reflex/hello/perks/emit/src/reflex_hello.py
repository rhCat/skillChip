#!/usr/bin/env python3
"""Confined, indexed Reflex hello. One LPP proposal, real file readback, OBSERVE."""
from __future__ import annotations
import json
import os
from pathlib import Path
import sys


def main() -> int:
    cue = os.environ.get("CUE", "")
    store = Path(os.environ.get("RECORD_STORE", ""))
    if cue != "hello_world" or not store.is_absolute() or not store.is_dir():
        print(json.dumps({"tool": "reflex_hello", "status": "refused", "code": "INVALID_INPUT"}))
        return 2
    try:
        from lpp.core.loader import load_blueprint
        from lpp.core.orchestrator import run_frame
        blueprint, error = load_blueprint(json.loads(Path(__file__).with_name("reflex_blueprint.json").read_text()))
        if error or blueprint is None or blueprint.id != "reflex_hello_world" or blueprint.version != "1.0":
            raise ValueError("INVALID_BLUEPRINT")
        state, context, traces, error = run_frame(blueprint, {"cue": cue}, "INVOKE", {}, {})
        steps = [[t.from_id, t.to_id] for t in traces]
        if error or state != "proposed" or context.get("text") != "Hello, world!" or steps != [["idle", "proposed"]]:
            raise ValueError("LPP_PROPOSAL_FAILED")
        greeting = store / "greeting.txt"
        greeting.write_bytes(b"Hello, world!\n")
        context["observed"] = greeting.read_bytes().decode("utf-8").removesuffix("\n")
        state, context, traces, error = run_frame(blueprint, context, "OBSERVE", {}, {})
        steps.extend([[t.from_id, t.to_id] for t in traces])
        if error or state != "completed" or context.get("observed_match") is not True or steps != [["idle", "proposed"], ["proposed", "completed"]]:
            raise ValueError("LPP_OBSERVATION_FAILED")
        result = {"schema": "reflex/hello/v0.1", "skill_id": "hello_world", "version": "1.0", "status": "completed", "text": context["observed"], "lpp_steps": steps, "local_check_passed": True, "action_authorized": False}
        (store / "hello_receipt.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
        print(json.dumps({"tool": "reflex_hello", "status": "ok", "receipt": "hello_receipt.json", "action_authorized": False}))
        return 0
    except Exception:
        print(json.dumps({"tool": "reflex_hello", "status": "error", "code": "LPP_OR_OUTPUT_FAILED"}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
