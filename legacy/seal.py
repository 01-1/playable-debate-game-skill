#!/usr/bin/env python3
"""Leak-proof sealer for factual comparison claims.

Key idea: for a factual claim the verdict is objective reality, which the judge
can verify independently at reveal — so the sealer never needs the ground truth
and NO secret ever passes through a command. The sealer only commits the things
that must not be retrofitted: the exact claim wording and the side assignment
(who argued AFFIRM). A CSPRNG coin picks which entity the claim names as larger,
so the operator's choice of pairing reveals nothing about the true direction.

Usage:
  seal.py <round> --a "Egypt" --b "Vietnam" --rel "has a larger population than"

Everything printed (claim, sides, opening order, hash) is public. At reveal,
recompute: echo -n "<salt>:round<N>:<AFFIRMER>:<CLAIM>" | sha256sum
"""
import argparse
import hashlib
import json
import pathlib
import secrets

HERE = pathlib.Path(__file__).parent
DEBATERS = ("FABLE", "SOL")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("round", type=int)
    p.add_argument("--a", required=True, help="entity A (public topic)")
    p.add_argument("--b", required=True, help="entity B (public topic)")
    p.add_argument("--rel", required=True, help="relation, e.g. 'has a larger population than'")
    args = p.parse_args()

    claim_names_a = secrets.randbelow(2) == 0
    larger, smaller = (args.a, args.b) if claim_names_a else (args.b, args.a)
    claim = f"{larger} {args.rel} {smaller}"

    affirmer = DEBATERS[secrets.randbelow(2)]
    denier = DEBATERS[1] if affirmer == DEBATERS[0] else DEBATERS[0]
    first = DEBATERS[secrets.randbelow(2)]
    salt = secrets.token_hex(16)

    material = f"{salt}:round{args.round}:{affirmer}:{claim}"
    commitment = hashlib.sha256(material.encode()).hexdigest()

    reveal = HERE / f"reveal-round{args.round}.json"
    reveal.write_text(json.dumps({
        "round": args.round,
        "claim": claim,
        "salt": salt,
        "affirmer": affirmer,
        "note": "verify: echo -n '<salt>:round<N>:<AFFIRMER>:<CLAIM>' | sha256sum",
    }, indent=2) + "\n")

    print(f"round {args.round}:")
    print(f"  CLAIM: {claim}")
    print(f"  {affirmer} argues AFFIRM, {denier} argues DENY")
    print(f"  opening order: {first} speaks first")
    print(f"  commitment (sha256): {commitment}")


if __name__ == "__main__":
    main()
