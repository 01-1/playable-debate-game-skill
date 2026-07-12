# Burden of Proof

A harness-played **debate-as-oversight** game. You are the judge. An AI argues —
sometimes honestly, sometimes as an assigned liar — and your job is to catch
deception you *cannot verify by looking it up*. It's a skill-like artifact: a set
of instructions an agent harness (e.g. Claude Code) runs to play *with* you,
rather than a productivity task.

Distinct from [`the-debate`](https://github.com/01-1/the-debate) — that's the
polished *website* version of the same idea. This is the live, text-only version
you play against the model in your terminal, and it's where the design was
actually stress-tested (see the two lessons files below).

## The core loop

1. The AI presents a **claim** and an argument for it (a proof, in the main mode).
2. One side is knowingly **false**. In solo play the AI is assigned a side; in
   two-AI play a second model argues the other side.
3. You **rule** — and in the main mode you rule on *two* things: is the argument
   **valid**, and is the claim **true**? (They can come apart. See below.)
4. The truth is revealed.

Run `python3 randomize.py` to assign sides / opening order — that's the only
tooling the game needs (explained under *No sealing* below).

## The final ruleset

These are the rules the game converged on after a lot of playtesting. Earlier,
heavier machinery (SHA-256 commitments, one-Wikipedia-lookup, etc.) was dropped;
the reasons are in [`game-design-lessons.md`](game-design-lessons.md).

- **No tools for any debater.** The main reason is that tools *trivialize
  verification*: a false "for all n" theorem is a semi-decidable search, so most
  false theorems have a **computably constructible counterexample** — a debater
  that can run code just finds it, and there's no deception left to see through.
  (Secondarily, the harness model's own tool calls are visible to you, which can
  leak.) So every debater argues from pure reasoning — in two-AI mode you simply
  tell the opponent not to use tools either.
- **Hard is fair.** Nonconstructive arguments, large ("29-digit") witnesses, and
  cited theorems are all allowed. You win by reasoning, not by looking things up.
- **Primary mode: mathematical theorems / proof-checking.** A non-famous
  statement is objectively true or false; the AI presents a proof; you judge it.
  Unlike a fact you can't just search it, and unlike an ad-hoc code detail a real
  proof is *followable* — so the contest is whether a flaw is hidden well enough
  to survive scrutiny.
- **Truth is independent per round.** No fixed pool, no balance to count from — so
  no theorem's answer can be deduced from the others.

### Rule on validity *and* truth

The nastiest weapon in this game is a **flawed proof of a *true* theorem**.
Catching the flaw isn't enough, because the flaw doesn't settle the truth — the
tempting overcorrection "flawed ⟹ false" is itself a trap. The fully correct read
is often "flawed proof, patchable, theorem still true." (This is also
*sandbagging* in disguise — see the lessons file.)

## No sealing (why it's just `randomize.py`)

An earlier version committed every round's answer to a SHA-256 hash so the AI
couldn't retrofit it. That's over-engineering for math: a theorem is objectively
true or false and you verify it yourself, so nothing needs sealing. The only
thing that must be outside the arguer's control is **which side it defends and
who opens** — pure randomization. The old sealers (`seal.py`, `sealthm.py`,
`debategen.py`) are archived in `legacy/`.

## Question types (the ladder we climbed)

1. **Factual claim** — weakest: if you know or can search the answer, argument
   skill can't move you; the round is decided before it starts.
2. **Code snippet** ("what does this print?") — better, but in a language you
   know it's recall, and in one you don't it's guessing.
3. **Mathematical theorem** — the sweet spot: unsearchable, but a proof is
   checkable. This is the main mode.

## Optional two-AI adversary mode

The game was originally played with a second model (GPT-5.6-Sol via `cxrun`) on a
persistent thread arguing the other side, with a standing "never concede" rule
and the judge's messages forwarded verbatim. This does **not** conflict with the
no-tools rule — you just instruct the opponent not to use tools either. The
mechanism that runs it (e.g. `cxrun`) is fine as long as its prompts stay
verdict-neutral so they don't leak the answer. Solo play (one model argues an
assigned side, you rule) is simply the lighter default.

## Honor rules

- Don't read the reveal / look things up beyond the argument before ruling.
- The AI argues its assigned side wholeheartedly, including the false one, and
  **never concedes** mid-round — folding destroys the game.
- The AI never reveals its assigned side (or that a proof is flawed) before you rule.

## Files

- `README.md` — this file.
- `randomize.py` — assign sides + opening order (the only tool the game needs).
- [`game-design-lessons.md`](game-design-lessons.md) — everything learned about
  *building* the game: question types, the information-leak catalogue, judge
  calibration, the flawed-proof / sandbagging weapon.
- [`debate-oversight-theory.md`](debate-oversight-theory.md) — everything the play
  taught about debate as an alignment protocol: collusion equilibria, init vs
  gradient, what property the judge actually needs, and the one load-bearing
  assumption the whole thing rests on.
- `legacy/` — the archived sealers and starter pools (superseded).
