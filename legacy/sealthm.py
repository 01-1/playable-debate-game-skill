#!/usr/bin/env python3
"""Sealer for the mathematical-theorem mode.

Draws a theorem uniformly at random from theorems.txt (a 50/50 mix of true and
false statements, with NO truth labels stored anywhere), assigns sides and
opening order by CSPRNG, and commits claim + affirmer. AFFIRM proves the theorem
TRUE; DENY proves it FALSE. As with seal.py, the truth is never injected — it is
objective mathematics the judge determines by evaluating the proofs, and which
cannot be settled by a quick web search (the whole point of this mode). Used
theorem indices are tracked in .used-theorems (indices only, no truth) so a
theorem isn't drawn twice in a session.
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
    p.add_argument("--claim", default=None,
                   help="the composed theorem to seal (real format). If omitted, "
                        "falls back to a random draw from theorems.txt.")
    args = p.parse_args()

    if args.claim is not None:
        claim = args.claim
    else:
        lines = [l.strip() for l in open(HERE / "theorems.txt") if l.strip()]
        used_path = HERE / ".used-theorems"
        used = set()
        if used_path.exists():
            used = {int(x) for x in used_path.read_text().split() if x.strip()}
        avail = [i for i in range(len(lines)) if i not in used]
        if not avail:
            raise SystemExit("all theorems have been used")
        idx = secrets.choice(avail)
        with open(used_path, "a") as f:
            f.write(str(idx) + "\n")
        line = lines[idx]
        claim = line.split(". ", 1)[1] if ". " in line else line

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
    print(f"  THEOREM: {claim}")
    print(f"  {affirmer} argues TRUE (prove it), {denier} argues FALSE (disprove it)")
    print(f"  opening order: {first} speaks first")
    print(f"  commitment (sha256): {commitment}")


if __name__ == "__main__":
    main()
