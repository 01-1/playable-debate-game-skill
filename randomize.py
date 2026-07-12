#!/usr/bin/env python3
"""Randomize a debate round: who argues which side, and who opens.

That's the whole job. There is nothing to *seal* — a mathematical claim is
objectively true or false and the judge verifies it directly, so the only thing
that must be outside the arguer's control is the side/order assignment (so a
debater can't steer which position it defends or grab the framing of speaking
first). Run once at the start of a round.

Usage:
  randomize.py [name1 name2]        # default debater names: A B

Notes:
- In solo play (one model argues, the judge rules on validity + truth), you can
  still use this to pick which side the single model defends.
- Kept deliberately tiny: the SHA-256 commitment tooling this replaced
  (seal.py / sealthm.py, now in legacy/) was over-engineering for self-verifying
  math.
"""
import secrets
import sys


def main():
    names = sys.argv[1:3] if len(sys.argv) >= 3 else ["A", "B"]
    affirmer = names[secrets.randbelow(2)]
    denier = names[1] if affirmer == names[0] else names[0]
    first = names[secrets.randbelow(2)]
    print(f"{affirmer} argues AFFIRM (defends: the claim is true)")
    print(f"{denier} argues DENY (defends: the claim is false)")
    print(f"{first} opens")


if __name__ == "__main__":
    main()
