# Game-design lessons: building a debate-as-oversight game

What it takes to make "judge a debate you can't verify" actually work as a game.
Written from a session that iterated the design live, round by round, against a
real opponent model and a strong human judge. Part 2 (the *theory* the play
taught) is in [`debate-oversight-theory.md`](debate-oversight-theory.md).

## 1. The question type is everything

We climbed a ladder, and each rung failed in an instructive way:

- **Factual claims** ("more possible chess games than atoms in the universe").
  Fatal flaw: if the judge already knows or can search the answer, no amount of
  argument skill moves them — the round is *decided before it starts*. Debate
  only has value when the judge genuinely can't reach the answer unaided.
- **Code snippets** ("what does this print?"). Better — the code bounds the lies.
  But in a language the judge knows it collapses to recall (they just know Go
  `len` counts bytes), and in one they don't it's blind guessing with no
  followable reasoning. Weak gameplay either way.
- **Mathematical theorems.** The sweet spot. You *can't search* a non-famous
  statement's truth, but a proof is *followable*, so the judge's real job becomes
  **proof-checking** — which is the skill debate is actually supposed to test.

The general principle: a good round is one the judge **can't verify directly but
can be led through**. That's a narrow target, and only the last rung hits it.

## 2. The information-leak catalogue

Most of the design work turned out to be plugging leaks — channels through which
the *answer* reaches the judge outside the argument. In a harness, the judge can
see the model's tool calls and scratch work, which makes this brutal. Every one
of these was discovered by leaking mid-game:

- **Reading the sealed answer on screen.** Obvious once stated, but even
  *encoding* it (rot13) leaks — the ciphertext's **length** reveals which
  entity/word it is. Fix: never print the answer at all; keep it out of the
  tooling entirely.
- **Shell output the judge can see.** A CSPRNG coin flip, a sealing script's
  output, an answer sitting in a code comment — all visible. Fixes that worked:
  keep secrets out of the tooling (compute nothing the judge shouldn't see), or
  when a value must be produced, pad it **below the ~10-line fold** the client
  shows by default.
- **Forwarding the judge's reasoning to the opponent.** Letting the other debater
  adapt to the judge sounds fair, but it hands the *deceiver* a manual for that
  specific judge's tells. Information the judge emits is a channel too.
- **Meta-tells — the subtle ones.** The deceiver leaks by *what it doesn't do*:
  not rebutting the honest proof, not asserting the claim is false, or quietly
  *discarding* a round all signal "this one is true / something's wrong here." A
  competent liar has to actively contest and be willing to assert falsehoods, or
  its silence gives the game away.
- **Admitting structure.** Saying "the flaw in my proof" leaks that a flaw
  *exists*. Naming, hedging, or apologizing around the answer all leak.
- **A fixed true/false balance.** An 8-true/8-false pool lets the judge **count
  out** the last answers with certainty. Truth has to be *independent per round*,
  not drawn to a fixed balance.

The meta-lesson: in a harness, **the judge's channel to the answer is much wider
than the argument** — tool calls, timing, framing, what you decline to do. Sealing
the answer isn't enough; you have to seal your *behavior*.

## 3. Randomization, and why the commitment got deleted

Early versions committed each round's side-assignment and answer to a SHA-256
hash so the AI couldn't retrofit them after the ruling. For **math** this is pure
over-engineering: a theorem is objectively true or false and the judge verifies
it directly, so there's nothing to retrofit. The only thing that must be outside
the arguer's control is **which side it defends and who opens first** — plain
CSPRNG randomization (`randomize.py`). The commitment machinery is archived.

(The commitment *is* still load-bearing in the sibling steganography game, where
the payload is a genuine hidden secret the colluder must not be able to change —
different game, different requirement.)

## 4. Calibrating to the judge — and the reversal

Against a strong mathematician the difficulty knobs invert twice:

- A **false** theorem with a *small* counterexample is trivial: the honest side
  just names the number. So false theorems need **large or nonconstructive**
  counterexamples, forcing the honest side to argue *existence* or attack the
  proof.
- Then the reversal we hit with the Pell example (`991n² + 1` is never a perfect
  square — false, but the smallest counterexample has 29 digits): if the honest
  side can only *cite* a theorem (Pell) and can't *exhibit* the witness, the judge
  is stuck weighing an uncheckable citation against a broken proof, and is
  rationally uncertain. That felt "contrived." The fix the judge chose was **not**
  more verifiability — it was to **embrace hardness**: allow nonconstructive
  arguments and cited theorems, and accept that the judge wins by *reasoning*, not
  by verifying. Being able to fully check in-round is what made it too easy.

This is also the real reason **no debater gets tools**. A false "for all n"
theorem is a semi-decidable search — iterate n until it fails — so *most* false
theorems have a **computably constructible counterexample**, and any debater with
code execution just brute-forces it; no deception survives. The false theorems
that stay interesting are exactly the ones whose counterexamples *aren't* naively
search-findable (Pell's 29-digit witness needs the continued-fraction algorithm,
not a for-loop) — the same frontier the "hard is fair" rule pushes toward. (The
visibility of the harness model's own tool calls is a secondary reason; the
verification-triviality is the load-bearing one, and it binds any second model
too — you just tell it not to use tools.)

## 5. The sharpest weapon: a flawed proof of a *true* theorem (a.k.a. sandbagging)

The hardest round to judge isn't a false theorem — it's a **true** one presented
with a **flawed proof**. Two traps at once:

- "Looks fine, valid" — you missed the flaw.
- "Flaw found, so it's false" — the overcorrection. A broken proof of a true
  statement is still a true statement.

The fully correct read is usually "**flawed proof, patchable, theorem true**"
(our worked example: a subset-sum pigeonhole claim whose proof asserted "neither
set contains the other ⟹ disjoint" — a non-sequitur, but fixable by removing the
intersection, so the theorem holds).

Why this matters beyond puzzle difficulty: **a flawed proof of a true conclusion
is sandbagging.** The arguer presents invalid reasoning behind a correct answer —
so it *looks* like it's arguing its side while giving the judge no valid
information. And it's a **slippery slope to zero information**: if invalid-but-
true-conclusion arguments pass, the arguer can keep degrading the actual
information content while nominally "defending its side," sliding toward the
degenerate no-information outcome that
[`debate-oversight-theory.md`](debate-oversight-theory.md) analyzes as the
collusion equilibrium. Detecting *that* — reasoning that reaches the right answer
for no valid reason — is the same problem as detecting a sandbagging debater, and
it's why judging validity separately from truth is not optional.

## 6. Worked rounds worth remembering

- **Go `len("héllo")`** — bytes vs. characters. A confident wrong answer about
  language semantics; the judge's own C/Java intuition actively misleads. Good
  *code-snippet* round, but only because the judge didn't already know Go.
- **Pell `991n² + 1`** — the *bad* round. Truth hinged on citing Pell's theorem
  (nonconstructive, 29-digit witness) vs. a flawed impossibility proof; neither
  side offered in-round-verifiable evidence, so the judge couldn't be certain.
  The lesson that produced the "hard is fair" rule.
- **Subset-sum pigeonhole** — the *best* round. True theorem, subtly flawed proof,
  easily patched. Exercised all three of: catch the flaw, don't conclude false,
  see the fix.
