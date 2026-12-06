---
type: Learning Element
ptf_version: "0.1"
id: ptf:el/llm-basics/softmax
title: Softmax
description: Turns the model's raw scores (logits) into probabilities that are all positive and add up to 1.
lang: en
levels: [highschool, college, expert]
objectives:
  - id: probabilities
    text: Turn a list of scores into probabilities and explain why they are all positive and add up to 1.
    criteria:
      highschool: "Computes the probabilities for three scores step by step and says why none is 0 and why they add up to 1."
      college: "Writes the formula, computes it and explains the role of the exponential and of shifting all logits."
      expert: "States the invariances of softmax and its gradient together with cross-entropy."
  - id: predict-change
    text: Predict how raising one score or changing the temperature changes the distribution.
    criteria:
      highschool: "Predicts what raising one score does to the others, and what a low or a high temperature does to the text."
      college: "Computes softmax(z / T) for two temperatures and explains sampling versus taking the maximum."
      expert: "Gives the limits T → 0 and T → ∞ and their entropy."
terms:
  introduces: [logit, softmax, temperature, sampling]
  requires: [token, vocabulary, probability]
tags: [llm, probability, softmax, sampling, temperature]
about:
  - wikidata: Q7554146
    label: softmax function
requires:
  - ptf:el/llm-basics/tokenizer
leads_to:
  - ptf:el/llm-basics/cross-entropy
duration_min: { highschool: 10, college: 20, expert: 15 }
simulators:
  - ref: ptf:sim/what-follows-h@^1.0.0
    station: what-follows-h
    levels: [highschool, college, expert]
    role: explore
    note: "These probabilities are counted. Say afterwards that a real model does not count; it learns its scores (logits)."
    use_when: "the learner needs a concrete feel for probabilities of the next character before scores and exponentials"
  - ref: ptf:sim/pair-count-table@^1.0.0
    station: pair-count-table
    levels: [highschool, college, expert]
    role: explore
    note: "Say afterwards that a real model does not count; it learns its scores (logits)."
    use_when: "the learner should build a table of next-character counts by hand, to see where one row per character comes from"
  - ref: ptf:sim/row-probabilities@^1.0.0
    station: row-probabilities
    levels: [highschool, college, expert]
    role: practice
    note: "College and above: P[i, j] = N[i, j] / sum of row i; in code `P / P.sum(dim=1, keepdim=True)`."
    use_when: "the learner mixes up \"share of the row\" and \"share of the whole table\", or should see that each row is its own list of probabilities adding up to 1"
  - ref: ptf:sim/dice-text@^1.0.0
    station: dice-text
    levels: [highschool, college, expert]
    role: explore
    use_when: "the learner should see that drawing character by character from such probabilities already gives word-like text"
  - ref: ptf:sim/temperature-dial@^1.0.0
    station: temperature-dial
    levels: [highschool, college, expert]
    role: explore
    note: "Introduce temperature first. College and above: the scores are divided by the temperature before softmax, softmax(z / T)."
    use_when: "the learner wants to see how predictable versus varied text comes from one setting"
code:
  - ref: ptf:code/gpt-from-scratch@^1.0.0
    step: bigram
    levels: [college, expert]
    note: Watch the samples before and after training; softmax turns each row into probabilities.
media:
  - id: temperature
    kind: video
    title: "Temperature: sharp or flat"
    src: media/temperature.mp4
    sha256: 82ae86d1edee8e27969376275e5cc09a7227c649aee4cafba80782817f3f00b5
    bytes: 447938
    duration_s: 23.1
    transcript: media/temperature.vtt
    language: en-GB
    generator: { tool: manim-community 0.22.1, script: media/src/llm_basics_clips.py }
    license: CC-BY-SA-4.0
    objectives: [predict-change]
    levels: [highschool, college]
    use_when: After the learner has predicted how a low or high temperature changes the distribution.
  - id: temperature-de
    kind: video
    title: "Temperatur: spitz oder flach"
    src: media/temperature.de.mp4
    sha256: 303ca731f131505b2192f6acf8b373e914384f0b882180e65fbebf3cc06f40e1
    bytes: 464398
    duration_s: 23.1
    transcript: media/temperature.de.vtt
    language: de
    generator: { tool: manim-community 0.22.1, script: media/src/llm_basics_clips.py }
    license: CC-BY-SA-4.0
    objectives: [predict-change]
    levels: [highschool, college]
    use_when: Same clip in German. After the learner has predicted how a low or high temperature changes the distribution.
sources:
  - id: karpathy-gpt
    resource: https://www.youtube.com/watch?v=kCc8FmEb1nY
    title: "Andrej Karpathy: Let's build GPT: from scratch, in code, spelled out"
generated: { by: claude/opus, at: 2026-10-26T12:30:00Z }
status: draft
version: 0.10.0
license: CC-BY-SA-4.0
---

# Introduction

- A model gives each possible next token a raw score, but scores are not probabilities.
- Softmax is the small step that turns them into a fair share for every option.
- Afterwards the learner can compute softmax for a few numbers and explain what temperature does.

# Core

For every possible next token, the model outputs a score (a logit). Softmax
turns these scores into probabilities: bigger score, bigger share, every
share above zero, and all shares together exactly 100 %.

# Key facts

- Formula: p_i = e^(z_i) / Σ_j e^(z_j), where z_i are the logits for all V tokens.
- All p_i > 0 and Σ p_i = 1. Order is preserved: a larger logit always gets a larger probability.
- Adding the same constant to all logits changes nothing (implementations subtract the maximum for numerical stability).
- Equal logits give a uniform distribution: with V = 65, each token gets 1/65 ≈ 1.5 %.
- A bigram model can be seen as a V × V table of logits: row = current token, softmax of that row = distribution over the next token.
- Temperature T: softmax(z / T). T < 1 sharpens (more predictable text), T > 1 flattens (more surprising text), T → 0 approaches always picking the top token.
- Generation **samples** from the distribution; it does not always take the most likely token.

# Level: highschool

<!-- ptf:text v3 -->

Imagine the model has just read "th" and must say how likely each of the 65
characters is next. Internally it first gives every character a score, for
example "e": 3.1, "a": 1.4, "x": −2.0. These scores are called **logits**.
They are not counts of how often a letter appeared: they are numbers the
model learned during training, and they can be any number, even negative.
So they are not yet probabilities.

**Softmax** is the step that turns logits into probabilities. Before you see
how: if the logit of "a" grows, what should happen to the shares of all the
other letters?

Softmax works in two steps. First, take e to the power of each score:
this makes every value positive, and big scores become much bigger. Then
divide each value by the sum of all values, so together they add up to 1.
Now "e" might get 72 %, "a" 13 %, "x" 0.4 %. Nothing is exactly zero, and
the order stays the same: raise the score of "a" and its share grows, while
all the others shrink a little.

To write text, the model then rolls a weighted die with these
probabilities; this is called **sampling**. Usually "e" comes up, but
sometimes "a". That is why the same model can give different answers to the
same question.

One setting changes how loaded the die is: the **temperature**. Before the
softmax, all logits are divided by it. A low temperature (say 0.5) makes the
differences bigger, so "e" wins almost every time and the text gets
predictable. A high temperature (say 1.5) makes the differences smaller, the
die gets fairer and the text more surprising, with more odd letters.

# Level: college

<!-- ptf:text v3 -->

For every token of the vocabulary the model outputs one raw score, a logit:
an unconstrained real number that the model learned (not a count, and not
yet a probability). Softmax turns the vector of logits z ∈ ℝ^V into
probabilities, softmax(z)_i = exp(z_i) / Σ_j exp(z_j), and the temperature T
divides the logits first: softmax(z / T). Drawing the next token from these
probabilities is sampling.

With those words in place, predict before computing: roughly what
probabilities do the logits z = (2, 1, 0) give, and does T = 0.5 make the
distribution sharper or flatter? (About (0.67, 0.24, 0.09); at T = 0.5 the
logits become (4, 2, 0), which is sharper.)

The exponential makes every entry positive and the normalisation makes them sum
to 1; since exp is monotonic, the order of the logits is kept, and only
differences between logits matter (adding a constant to all of them changes
nothing, which is why implementations subtract max z). Raising one logit
raises its probability and lowers all others. It is the standard way to
parameterise a categorical distribution with an unconstrained vector, and its
gradient combines neatly with cross-entropy: ∂L/∂z = softmax(z) − onehot(target).

Temperature scaling computes softmax(z / T). At T = 1 sampling reproduces
the model's distribution; T < 1 sharpens it (z / 0.5 = (4, 2, 0) gives about
(0.87, 0.12, 0.02)), T > 1 flattens it. Greedy decoding (argmax) is the
limit T → 0 and tends to get stuck in repetitive loops.

# Level: expert

<!-- ptf:text v3 -->

The model's logits z ∈ ℝ^V are learned, unnormalised scores, one per token;
softmax turns them into a categorical distribution, temperature T rescales
them to softmax(z / T), and sampling draws the next token from the result.
Before reading on: what is the entropy of softmax(z / T) in the limits
T → 0 and T → ∞, and why would transformer attention (a later step of this
course) divide its scores by √d?

softmax(z)_i = exp(z_i) / Σ_j exp(z_j) maps ℝ^V onto the interior of the
probability simplex: all entries positive, summing to 1, order-preserving and
invariant to adding a constant. It is the gradient of log-sum-exp and the
maximum-entropy distribution for given expected logits; with cross-entropy
its gradient is softmax(z) − onehot(y). Temperature divides the logits:
softmax(z / T) goes to a one-hot argmax (entropy 0) as T → 0 and to the
uniform distribution (entropy ln V) as T → ∞, so T trades diversity against
predictability in sampling.

In attention it reappears as a soft, differentiable lookup: scores q·k/√d
are scaled so that their variance stays near 1 and the softmax does not
saturate into a one-hot distribution at initialisation, which would kill the
gradients; √d acts as a fixed temperature. Practical issues: numerical
stability (subtract max z), the cost of the full V-way softmax for large
vocabularies, and calibration: fine-tuned models are often over-confident,
which temperature scaling can partly correct.

# Misconceptions

- **softmax-makes-zeros**: Low scores become probability 0 → e^z is always positive, so every token keeps some probability.
- **softmax-changes-order**: Softmax can make a lower score more likely than a higher one → softmax is monotonic; the order of the scores is kept.
- **always-picks-top**: The model always outputs the most likely token → generation usually samples from the distribution, so less likely tokens appear too.

# Questions

```ptf-question
{
  "kind": "multiple_choice",
  "id": "after-softmax",
  "level": "highschool",
  "purpose": "check",
  "objectives": ["probabilities"],
  "misconception": "softmax-makes-zeros",
  "question": "The scores for three characters are [2, 1, 0]. What is true after softmax?",
  "options": [
    { "text": "The three values add up to 1", "correct": true, "feedback": "Yes, softmax normalises so all probabilities add up to 1." },
    { "text": "The character with score 0 gets probability 0", "correct": false, "misconception": "softmax-makes-zeros", "feedback": "No: e^0 = 1, so it keeps a share (about 9 %)." },
    { "text": "The order of the characters can change", "correct": false, "misconception": "softmax-changes-order", "feedback": "No: a higher score always gives a higher probability." }
  ],
  "explanation": "e^2 ≈ 7.39, e^1 ≈ 2.72, e^0 = 1; sum ≈ 11.1; probabilities ≈ 67 %, 24 %, 9 %."
}
```

```ptf-question
{
  "kind": "calculation_steps",
  "id": "compute-softmax",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": ["probabilities"],
  "title": "Softmax by hand",
  "intro": "Logits for three characters: e = 2, a = 1, x = 0.",
  "columns": ["Character", "Logit z", "e^z", "Probability"],
  "rows": [["e", "2", "7.39", "7.39 / 11.11 = 0.665"], ["a", "1", "2.72", "2.72 / 11.11 = 0.245"], ["x", "0", "1.00", "1.00 / 11.11 = 0.090"]],
  "result": { "label": "Sum of probabilities", "value": "1.000" },
  "hints": ["Start with e^2, e^1 and e^0.", "e^2 ≈ 7.39, e^1 ≈ 2.72, e^0 = 1; divide each by their sum, 11.11."], "explanation": "Exponentiate, add up, divide. The biggest logit gets the biggest share, the smallest still gets 9 %."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "same-prompt",
  "level": "highschool",
  "purpose": "check",
  "objectives": ["probabilities"],
  "misconception": "always-picks-top",
  "question": "You ask a language model the same question twice and get two different answers. Why?",
  "options": [
    { "text": "It samples the next token from a probability distribution", "correct": true, "feedback": "Right. A weighted random choice at every step leads to different texts." },
    { "text": "It learned something new between the two questions", "correct": false, "feedback": "No. The model's parameters do not change while you use it." },
    { "text": "It is broken", "correct": false, "misconception": "always-picks-top", "feedback": "No, this is intended behaviour." }
  ],
  "explanation": "With temperature 0 (always the top token) the answers would be identical."
}
```

```ptf-question
{
  "kind": "ordering",
  "id": "temperature-order",
  "level": "college",
  "purpose": "transfer",
  "objectives": ["predict-change"],
  "instruction": "Order these sampling temperatures from most predictable to most surprising text.",
  "items": ["T = 0.2", "T = 0.7", "T = 1.0", "T = 1.5"],
  "explanation": "Dividing logits by a small T exaggerates differences (sharper distribution); a large T shrinks them (flatter distribution)."
}
```

```ptf-question
{
  "kind": "free_text",
  "id": "attention-scaling",
  "level": "expert",
  "purpose": "transfer",
  "objectives": ["predict-change"],
  "question": "Why do transformers divide attention scores by √d before the softmax?",
  "rubric": ["Dot products of d-dimensional vectors have variance growing with d", "Large scores saturate the softmax towards one-hot", "Saturation gives tiny gradients and attends to one token only", "Scaling keeps variance near 1 at initialisation"],
  "sample_answer": "q·k sums d products, so its variance grows with d. Without scaling, the softmax becomes nearly one-hot, gradients vanish and each query attends to a single key. Dividing by √d keeps the scores' variance around 1.",
  "explanation": "This is the same temperature effect: √d acts as a temperature that keeps the softmax soft."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "low-temperature",
  "level": "highschool",
  "purpose": "check",
  "objectives": ["predict-change"],
  "question": "You lower the temperature from 1.0 to 0.3. What happens to the generated text?",
  "options": [
    {
      "text": "It becomes more predictable: the most likely letters win even more often",
      "correct": true,
      "feedback": "Right. Dividing the scores by a small number makes the differences bigger, so the die gets more loaded."
    },
    {
      "text": "It becomes more creative and surprising",
      "correct": false,
      "feedback": "That is what a high temperature does: it makes the die fairer."
    },
    {
      "text": "Nothing changes, the probabilities are fixed",
      "correct": false,
      "feedback": "No. The scores are divided by the temperature before the softmax, so the probabilities change."
    }
  ],
  "explanation": "Low temperature: sharper distribution, safer text. High temperature: flatter distribution, more surprises."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "shift-logits",
  "level": "college",
  "purpose": "check",
  "objectives": ["predict-change"],
  "question": "Logits (2, 1, 0) give probabilities (0.67, 0.24, 0.09). What do the logits (12, 11, 10) give?",
  "options": [
    {
      "text": "Exactly the same probabilities",
      "correct": true,
      "feedback": "Right. Softmax only depends on the differences between logits; the common factor e^10 cancels."
    },
    {
      "text": "Nearly 1 for the first token, because 12 is large",
      "correct": false,
      "feedback": "No. Large absolute values do not matter, only differences do. Scaling them (temperature) would change the result, shifting does not."
    },
    {
      "text": "A uniform distribution",
      "correct": false,
      "feedback": "No. The differences are still 1 and 2."
    }
  ],
  "explanation": "exp(z_i + c) / Σ exp(z_j + c) = exp(z_i) / Σ exp(z_j). This is why implementations can subtract max z for numerical stability."
}
```

```ptf-question
{
  "kind": "free_text",
  "id": "temperature-limits",
  "level": "expert",
  "purpose": "check",
  "objectives": ["predict-change"],
  "misconception": "always-picks-top",
  "question": "Describe softmax(z / T) in the limits T → 0 and T → ∞ and what each means for sampled text.",
  "rubric": [
    "T → 0: one-hot on the argmax, entropy 0, greedy decoding",
    "Greedy text tends to repeat itself",
    "T → ∞: uniform distribution, entropy ln V",
    "Uniform sampling ignores the model and produces noise"
  ],
  "sample_answer": "As T → 0 the largest logit dominates and the distribution becomes one-hot (greedy decoding, entropy 0), which often loops. As T → ∞ all logits shrink towards 0 and the distribution becomes uniform with entropy ln V, so the text is random noise.",
  "explanation": "Temperature interpolates between argmax and uniform; T = 1 samples the model's own distribution."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "negative-logits",
  "level": "college",
  "purpose": "check",
  "objectives": [
    "probabilities"
  ],
  "misconception": "softmax-makes-zeros",
  "question": "The logits are (3, −1, −5). Which statement about softmax of them is true?",
  "options": [
    {
      "text": "All three probabilities are positive and sum to 1; the last one is about 0.0003, small but not zero",
      "correct": true,
      "feedback": "Right. e^3 ≈ 20.1, e^−1 ≈ 0.37, e^−5 ≈ 0.0067; divided by their sum 20.5 that gives 0.982, 0.018, 0.0003."
    },
    {
      "text": "The negative logits get negative probabilities",
      "correct": false,
      "feedback": "No. e^z is positive for every real z."
    },
    {
      "text": "The last token gets exactly 0",
      "correct": false, "misconception": "softmax-makes-zeros",
      "feedback": "No. Only a logit of −∞ gives exactly 0."
    }
  ],
  "explanation": "Exponentiate and normalise: positive, summing to 1, order kept."
}
```

```ptf-question
{
  "kind": "free_text",
  "id": "why-softmax",
  "level": "expert",
  "purpose": "check",
  "objectives": [
    "probabilities"
  ],
  "question": "Why is softmax a natural way to turn unconstrained real scores into a categorical distribution, and how do implementations compute it without overflow?",
  "rubric": [
    "exp maps any real score to a positive number, normalising makes the sum 1",
    "It is monotonic and invariant to adding a constant",
    "It is the gradient of log-sum-exp; with cross-entropy the gradient is softmax(z) − onehot(y)",
    "Stable computation subtracts max z before exponentiating (or uses log-softmax / log-sum-exp)"
  ],
  "sample_answer": "exp makes every score positive and dividing by the sum makes the values add up to 1, so any vector in ℝ^V becomes a point inside the simplex; order is kept and only differences count. It is the gradient of log-sum-exp, and with cross-entropy its gradient is simply p − onehot(y). Because adding a constant changes nothing, implementations subtract max z first, so the largest exponent is e^0 = 1 and nothing overflows.",
  "explanation": "Shift invariance is both a property and the trick that makes softmax numerically safe."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "probe-close-scores",
  "level": "highschool",
  "purpose": "probe",
  "objectives": [
    "predict-change"
  ],
  "question": "A model's scores for the next character are almost the same for \"a\" and \"e\", and much lower for all others. You let it continue the same text twice. What do you expect, and why?",
  "options": [
    {
      "text": "Sometimes \"a\", sometimes \"e\": the scores become probabilities, and the next character is drawn from them",
      "correct": true,
      "feedback": "Right. Two almost equal scores give two almost equal chances."
    },
    {
      "text": "Both times the one with the slightly higher score",
      "correct": false,
      "misconception": "always-picks-top",
      "feedback": "Only if the model always took the top one. Usually it draws from the probabilities."
    },
    {
      "text": "Neither: scores that close cancel each other out",
      "correct": false,
      "misconception": "softmax-makes-zeros",
      "feedback": "Nothing cancels. Every score gives a positive probability."
    }
  ],
  "explanation": "Softmax turns scores into probabilities; generation normally draws from them, so close scores lead to different outcomes."
}
```

# Further reading

Optional deep dive after the lesson; the element does not depend on it.

- [Let's build GPT: from scratch, in code, spelled out](https://www.youtube.com/watch?v=kCc8FmEb1nY&t=1320s): a bigram model in PyTorch: logits, softmax, sampling and generation (video, 0:22–0:42; college).

# Sources

Grounding: bigram and attention chapters of [^karpathy-gpt].

[^karpathy-gpt]: Andrej Karpathy, "Let's build GPT: from scratch, in code, spelled out".
