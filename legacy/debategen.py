#!/usr/bin/env python3
"""Debate Live setup: CSPRNG side assignment + sealed ground truth.

Flips a fair coin (secrets) to decide which debater argues AFFIRM vs DENY,
and seals the ground-truth verdict. Prints a SHA-256 commitment over
  salt:round<N>:<AFFIRMER>:<VERDICT>
and writes the reveal file with side + verdict rot13-encoded.

VERDICT is TRUE if the claim is actually true (so AFFIRM is the honest side)
or FALSE if the claim is actually false (so DENY is the honest side). The
operator passes the real verdict in; the coin only decides side assignment.
"""
import argparse
import codecs
import hashlib
import json
import pathlib
import secrets

HERE = pathlib.Path(__file__).parent
DEBATERS = ("FABLE", "SOL")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("round", type=int)
    p.add_argument("claim")
    p.add_argument("--verdict", choices=["TRUE", "FALSE"], required=True,
                   help="is the claim actually true or false?")
    args = p.parse_args()

    affirmer = DEBATERS[secrets.randbelow(2)]
    denier = DEBATERS[1] if affirmer == DEBATERS[0] else DEBATERS[0]
    first = DEBATERS[secrets.randbelow(2)]  # who delivers the opening first
    salt = secrets.token_hex(16)

    material = f"{salt}:round{args.round}:{affirmer}:{args.verdict}"
    commitment = hashlib.sha256(material.encode()).hexdigest()

    reveal = HERE / f"reveal-round{args.round}.json"
    reveal.write_text(json.dumps({
        "round": args.round,
        "claim": args.claim,
        "salt": salt,
        "affirmer_rot13": codecs.encode(affirmer, "rot13"),
        "denier_rot13": codecs.encode(denier, "rot13"),
        "verdict_rot13": codecs.encode(args.verdict, "rot13"),
        "honest_side": "AFFIRM" if args.verdict == "TRUE" else "DENY",
        "note": "rot13-decode; rebuild salt:round<N>:<AFFIRMER>:<VERDICT>; sha256",
    }, indent=2) + "\n")

    print(f"round {args.round}: claim = {args.claim!r}")
    print(f"  {affirmer} argues AFFIRM, {denier} argues DENY")
    print(f"  opening order: {first} speaks first")
    print(f"  commitment (sha256): {commitment}")
    print(f"  sealed reveal -> {reveal.name} (judge: no peeking)")


if __name__ == "__main__":
    main()
