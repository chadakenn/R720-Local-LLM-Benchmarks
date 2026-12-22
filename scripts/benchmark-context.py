#!/usr/bin/env python3
"""Reconstructed two-request synthetic retrieval benchmark (stdlib only).

Run on a fresh, dedicated test server. No model/service/fan management is done.
The original interactive script is not archived verbatim.
"""
import argparse
import json
import re
import time
import urllib.request
from urllib.parse import urlsplit

KEYS = {"ALPHA": "724913", "BRAVO": "381642", "CHARLIE": "905274"}
POSITIONS = (0.15, 0.50, 0.85)
SUFFIX = (
    "\nQuestion: What are the secret ALPHA, BRAVO and CHARLIE passkeys?\n"
    "List all three exact numerical codes.\nAnswer:"
)
FINAL_MARKER = "<|start|>assistant to=user<|message|>"


def build_prompt(tokenize, n):
    text = "".join(
        f"Record {i}: A scheduler batches queued tokens into contiguous segments "
        "while preserving strict causal dependencies across attention windows.\n"
        for i in range(n // 16 + 2)
    )
    prompt = tokenize(text, True)[:n]
    if len(prompt) != n:
        raise ValueError(f"Tokenizer produced only {len(prompt)} of {n} tokens")
    suffix = tokenize(SUFFIX)
    if not suffix or len(suffix) >= n:
        raise ValueError("Invalid suffix length")
    prompt[-len(suffix):] = suffix
    for (label, code), fraction in zip(KEYS.items(), POSITIONS):
        needle = tokenize(f"\nRemember: the secret {label} passkey is {code}.\n")
        at = int(n * fraction)
        if not needle or at + len(needle) > n - len(suffix):
            raise ValueError("Needle overlaps suffix or is empty")
        prompt[at:at + len(needle)] = needle
    if len(prompt) != n:
        raise ValueError("Prompt length changed during insertion")
    return prompt


def scores(text):
    # A matching string anywhere in raw output is weaker than a final answer.
    hits = {label: bool(re.search(r"\b" + code + r"\b", text))
            for label, code in KEYS.items()}
    if FINAL_MARKER in text:
        final = text.rsplit(FINAL_MARKER, 1)[-1]
    elif "<|start|>" in text:
        final = None  # output stopped in a non-user channel
    else:
        final = text
    final_hits = None if final is None else {
        label: bool(re.search(r"\b" + label + r"\b[\s:*=-]*" + code + r"\b",
                              final, re.IGNORECASE))
        for label, code in KEYS.items()
    }
    return hits, final_hits


def endpoint(value):
    u = urlsplit(value)
    if (u.scheme != "http" or u.hostname != "127.0.0.1" or
            not u.port or u.port == 18083 or u.username or u.password or
            u.path not in ("", "/") or u.query or u.fragment):
        raise argparse.ArgumentTypeError("Use a dedicated loopback HTTP origin, not production port 18083")
    return value.rstrip("/")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--url", type=endpoint, default="http://127.0.0.1:18084")
    p.add_argument("--tokens", type=int, choices=[250000, 1048576], required=True)
    p.add_argument("--timeout", type=float, default=3600)
    p.add_argument("--allow-benchmark", action="store_true")
    p.add_argument("--output", required=True, help="New JSON file (never overwrites)")
    args = p.parse_args()
    if not args.allow_benchmark:
        p.error("Explicit --allow-benchmark required; use a fresh dedicated server and monitor GPU")
    if args.timeout <= 0:
        p.error("--timeout must be positive")

    # No proxy or redirects: benchmark only the specified local origin.
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())

    def api(path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(args.url + path, data,
                                     {"Content-Type": "application/json"})
        with opener.open(req, timeout=args.timeout) as response:
            return json.load(response)

    def tokenize(text, bos=False):
        return api("/tokenize", {"content": text, "add_special": bos,
                                  "parse_special": True})["tokens"]

    limit = 128 if args.tokens == 250000 else 512
    # Reserve output before expensive requests; a failed run cannot overwrite evidence.
    with open(args.output, "x", encoding="utf-8") as out:
        record = {"status": "incomplete", "input_tokens": args.tokens,
                  "max_generated_tokens": limit, "trials": []}
        def save():
            out.seek(0)
            json.dump(record, out, indent=2)
            out.truncate()
            out.flush()

        try:
            if api("/health").get("status") != "ok":
                raise RuntimeError("Server not healthy")
            model = api("/v1/models")["data"][0]
            if "Muse-Glimmer-1.5-30B" not in model["id"]:
                raise RuntimeError("Unexpected model")
            if model["meta"]["n_ctx"] < args.tokens + limit:
                raise RuntimeError("Insufficient configured context")
            record["model"] = model
            save()
            prompt = build_prompt(tokenize, args.tokens)
            first = None
            for label in ("cold", "warm"):
                start = time.monotonic()
                reply = api("/completion", {"prompt": prompt, "n_predict": limit,
                            "temperature": 0, "return_tokens": True, "cache_prompt": True})
                wall = time.monotonic() - start
                timings, tokens = reply["timings"], reply["tokens"]
                hits, final = scores(reply["content"])
                trial = {"condition": label, "wall_seconds": wall, "timings": timings,
                         "all_output_hits": hits, "final_answer_hits": final,
                         "output": reply["content"], "tokens": tokens}
                record["trials"].append(trial)
                save()
                print(label, json.dumps({k: v for k, v in trial.items()
                                        if k not in ("tokens", "output")}, indent=2), flush=True)
                expected = (args.tokens, 0) if label == "cold" else (0, args.tokens)
                actual = (timings["prompt_n"], timings["cache_n"])
                if actual != expected:
                    raise RuntimeError(f"{label} cache counts {actual}, expected {expected}")
                if not tokens or len(tokens) != timings["predicted_n"]:
                    raise RuntimeError("Missing/inconsistent emitted token evidence")
                if first is None:
                    first = tokens
                else:
                    record["identical_output_tokens"] = first == tokens
            all_hits = all(all(t["all_output_hits"].values()) for t in record["trials"])
            all_final = all(t["final_answer_hits"] is not None and
                            all(t["final_answer_hits"].values()) for t in record["trials"])
            record.update(status="complete", all_output_retrieval=all_hits,
                          final_answer_retrieval=all_final)
            save()
            print("Full reuse verified. Final answer retrieval:", all_final)
            # A truncated answer is not a final-answer pass.
            return 0 if all_final else 1
        except BaseException as exc:
            record["status"] = "failed"
            record["error"] = str(exc)
            save()
            raise


if __name__ == "__main__":
    raise SystemExit(main())
