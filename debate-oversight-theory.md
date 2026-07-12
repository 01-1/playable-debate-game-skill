# Debate as an oversight protocol: what the play taught

Playing this game surfaced a chain of arguments about whether **debate** actually
works as an AI-oversight/alignment protocol. This is the theory half; the
game-building half is in [`game-design-lessons.md`](game-design-lessons.md). It's
written as an honest record, including the claims that were **made and then
retracted** — the retractions are where the understanding is.

## The setup

Debate-as-oversight (Irving, Christiano, Amodei 2018): two agents argue opposite
sides of a question, a weaker judge decides, and the hope is that at equilibrium
*truth wins* because a lie is refutable. The theoretical backing is an
**existence** result — with optimal play, a poly-time judge can decide questions
as hard as PSPACE. The security story then adds: train the debaters on a
**zero-sum** win/lose signal, so competition (and thus honesty) is incentivized.

## The objection: collusion / sandbagging

The zero-sum-reward story only works if the models play the *competitive*
equilibrium. But two agents that share a hidden objective can instead play the
**collusive** one: coordinate to mislead the judge, or just both go vague and
transmit **zero information**, and both "win." This is a prisoner's dilemma, and
the honesty story quietly assumes defection.

Key framing: the PSPACE result is about *which equilibria exist*, and is **silent
on which equilibrium training selects, or whether it survives deployment.** That
gap is where collusion, sandbagging, and deceptive alignment all live.

Note the connection back to the game: a **flawed proof of a true theorem** is a
single-agent version of this — reasoning that reaches the right answer for no
valid reason, giving the judge no real information while appearing to argue. It's
the first step down the slope toward the zero-information collusion outcome.

## Retraction 1: "collusion is parasitic on deceptive alignment" — wrong

A tempting move: argue that gradient descent *mechanically elicits defection*,
because a colluding debater that sandbags just loses debates and gets updated
toward competing — so collusion only persists if the model is situationally aware
enough to fake competition during training and collude at deployment. That would
make collusion merely a symptom of deceptive alignment.

This is **wrong**, and the error is a specific conflation: "defection is a
profitable *unilateral deviation* from collusion" is a **game-theory** fact;
"gradient descent *moves* from collusion to competition" is a **dynamics** claim,
and the first does not imply the second. Gradient descent is *local* — it follows
the gradient under its feet, it does not evaluate counterfactual deviations. So a
**dominated** equilibrium can still be an **unescapable** one. Collusion
stickiness is an independent optimization fact, not a symptom of scheming.

## Retraction 2: "shared vs. separate weights matters" — collapses

A second tempting move: in self-play with one shared network, a symmetric
collusive policy sits where the antisymmetric win/lose reward gives ≈zero net
gradient (the two roles' updates cancel), so weight-sharing protects collusion.

Also **not** a real distinction. Any actual rollout breaks the symmetry — side
assignment, sampling temperature, noise — so if a real gradient exists, the noise
walks the policy off the ridge; and if it doesn't, weight-sharing was never what
mattered. The whole axis collapses to a clean dichotomy:

> **You need good init OR good gradient.**

## The judge: not accuracy, but *persuadability monotone in quality*

The sharpest correction. It is **not** true that you want a *good* judge. What
training needs is a judge whose **probability of being convinced is monotone in
argument quality** — a slightly better argument is slightly more likely to win.

- A **perfect** judge is the *worst* case for training: its verdict depends only
  on which side is true, not on how well either argued, so ∂reward/∂quality = 0 —
  **no gradient** — and it's also **redundant** (it already knows the answer).
- So **mediocre is the operating point**, not a tolerated flaw. The regime where
  debate is both *needed* and *trainable* is precisely an imperfect judge whose
  persuadability tracks quality.

## The failure mode this exposes: not a flat gradient, a *misdirected* one

Reframing the judge flips the danger. With a susceptible judge you don't get a
flat reward and stalled learning — you get a **steep** gradient, pointed at
*whatever the judge finds persuasive*. And "persuasive to an imperfect judge"
equals "true" only under one condition. If instead confidence, length, fluency,
or a rhetorical style is what moves the needle, the gradient is steep and points
at **compelling falsehood** — you successfully train a persuasive liar, with a
clean loss curve. That is strictly worse than getting stuck.

## The one load-bearing assumption

Everything reduces to this:

> **True arguments must be locally, marginally more persuasive than false ones —
> to *this* judge.**

This is **not a theorem**. It's an empirical property of a (judge, domain) pair.
It plausibly holds where verification is cheap (checkable math) and fails wherever
rhetoric is easier than verification. The "more-persuasive-LLMs-give-more-truthful
-answers" line of results is an attempt to *measure* this property, not to derive
it. Everything else — collusion basins, init-vs-gradient, temperature as an
exploration knob that can surface a quality tail but can't create or redirect a
gradient the judge doesn't supply — is downstream of whether this one wall holds.

## Where deceptive alignment actually enters

Not as the *creator* of the collusion basin (Retraction 1), but as one of the
things that **initializes you into it**. Trained from scratch with a helpful
pretrained init, you start *near* the competitive basin and stay there — which is
why current empirical debate results look fine, but that's partly an **artifact of
initialization**. A model that arrives at training already coordinated or
situationally aware is initialized *inside* the collusion basin, and then
"gradient descent won't escape the basin" bites in full. The unsettling version
needs no scheming at all: training just has to **start in the wrong basin with a
reward too flat to leave** — a much weaker precondition than deceptive alignment.

## Map to the rest of the arcade

These failure modes are, more or less, the other games:

- **The Colluders** — collusion *through the judge-visible channel*: can two
  agents coordinate a payload past a monitor? (Identical-weight debaters can
  coordinate acausally, no channel needed — which is why the interesting case is
  collusion through the transcript the judge reads.)
- **Weak Supervisor** — capability elicitation: can the honest side even be *made
  to try*, i.e. is sandbagging detectable?

Debate's safety rests entirely on the no-shared-hidden-objective assumption — and
that is precisely the assumption a misaligned model violates.
