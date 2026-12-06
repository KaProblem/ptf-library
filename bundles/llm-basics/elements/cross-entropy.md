---
type: Learning Element
ptf_version: "0.1"
id: ptf:el/llm-basics/cross-entropy
title: Cross-entropy loss
description: The loss measures how surprised the model is by the real next token; training means making that surprise smaller on average.
lang: en
levels: [highschool, college, expert]
objectives:
  - id: surprise
    text: Explain the loss as the model's surprise at the real next token, and compute −ln p for an example.
    criteria:
      highschool: "Says that the loss is small when the real next token got a high probability, and computes −ln p for one example with a calculator."
      college: "Computes −ln p and the loss of a uniform guess, and explains why a probability of 0 is fatal."
      expert: "Converts between nats, bits and perplexity and relates the loss to entropy plus KL divergence."
  - id: average-loss
    text: Explain why training means making the average loss smaller.
    criteria:
      highschool: "Explains that training lowers the average loss over many examples and why the loss on unseen text is the honest number."
      college: "Distinguishes training and validation loss and reads overfitting from the two curves."
      expert: "Explains minimising the mean cross-entropy as maximum likelihood and what bounds the loss from below."
terms:
  introduces: [loss, cross-entropy, validation loss, overfitting]
  requires: [logit, softmax, probability]
tags: [llm, loss, cross-entropy, training]
about:
  - wikidata: Q1685498
    label: cross entropy
requires:
  - ptf:el/llm-basics/softmax
leads_to:
  - ptf:el/llm-basics/bigram-model
duration_min: { highschool: 15, college: 20, expert: 15 }
simulators:
  - ref: ptf:sim/surprise-meter@^1.0.0
    station: surprise-meter
    levels: [highschool, college, expert]
    role: explore
    note: "Introduce the loss as surprise first. College and above: this is the negative log-likelihood of one target."
    use_when: "the learner should get a feel for −ln(p) for one prediction before any average"
  - ref: ptf:sim/text-loss@^1.0.0
    station: text-loss
    levels: [highschool, college, expert]
    role: explore
    note: "College and above: this average is exactly what `F.cross_entropy` returns."
    use_when: "the learner should see the loss of a whole text as the average surprise, on a text the model expects and one it does not"
  - ref: ptf:sim/read-more-text@^1.0.0
    station: read-more-text
    levels: [highschool, college, expert]
    role: practice
    note: "Say what validation loss means before opening it. The model here learns by counting; a trained bigram table ends in the same place."
    use_when: "the learner should see the loss fall during training and what loss a model that knows nothing has"
code:
  - ref: ptf:code/gpt-from-scratch@^1.0.0
    step: bigram
    levels: [college, expert]
    note: Compare the printed loss before training with ln 65.
sources:
  - id: karpathy-gpt
    resource: https://www.youtube.com/watch?v=kCc8FmEb1nY
    title: "Andrej Karpathy: Let's build GPT: from scratch, in code, spelled out"
generated: { by: claude/opus, at: 2026-10-26T12:30:00Z }
status: draft
version: 0.8.0
license: CC-BY-SA-4.0
---

# Introduction

- To improve a model, we need one number that says how wrong it is.
- That number is the loss, and it measures surprise.
- Afterwards the learner can read a loss value, compare it with a random guess and explain what training lowers.

# Core

For each position in the training text, look at the probability the model
gave to the token that really came next. The loss is −ln of that
probability: 0 if the model was sure and right, large if it thought the real
token was unlikely. The overall loss is the average over all positions.

# Key facts

- Per position: loss = −ln p(correct token).
- p = 1 → 0; p = 0.5 → 0.69; p = 0.1 → 2.30; p = 0.01 → 4.61; p → 0 → infinity.
- Guessing uniformly over V = 65 characters gives −ln(1/65) = ln 65 ≈ 4.17. A freshly initialised bigram model starts slightly worse, about 4.87, because its random scores are not exactly uniform.
- A trained character bigram model on Shakespeare reaches about 2.5; a small transformer about 1.5.
- Loss is measured on training data and separately on held-out **validation** data; if only the training loss falls, the model is memorising (overfitting).
- e^loss is the **perplexity**: the effective number of tokens the model is choosing between. Loss 2.5 ≈ perplexity 12.

# Level: highschool

<!-- ptf:text v2 -->

How do you tell whether a model's guesses are good? Counting right and wrong
answers is too crude: a model that gives the right character 49 % is much
better than one that gives it 2 %, even if both picked something else as
their top guess.

So we ask a different question: **how surprised was the model** by what
really came next? If it gave the right character 100 %, there is no surprise
at all: loss 0. If it gave it 50 %, a little surprise: 0.69. If it gave it
only 1 %, big surprise: 4.6. The formula behind these numbers is −ln(p), and
p = 0 would mean infinite surprise, so a model must never rule anything out
completely.

To judge a whole text, we take the average surprise over all characters.
A model that guesses blindly among 65 characters gives each 1/65 and has an
average loss of about 4.17; a simple trained model gets to about 2.5.
Training a model means nudging its numbers again and again so that this
average gets smaller. Check it on text the model has never trained on, too:
if the loss only falls on the training text, the model is just memorising.

# Level: college

<!-- ptf:text v3 -->

The loss measures how surprised the model is by the real next token: −ln of
the probability the model gave that token, averaged over all positions;
cross-entropy is its formal name. Compute before reading on: the model gives
the true next character probability 0.1. What is the loss at this position?
(−ln 0.1 ≈ 2.30.)

With logits z_t at position t and target token y_t, the loss is
L = −(1/N) Σ_t ln softmax(z_t)[y_t]: the model's surprise −ln p at the real
next token, averaged over all N positions. Unlike an error count, it rewards
putting high probability on the right token even when it is not the top
guess, and it punishes confident mistakes without bound (p → 0 gives
L → ∞). This is the cross-entropy between the one-hot data distribution and
the model's distribution, and it equals the negative log-likelihood of the
data under the model. Training lowers the average loss by gradient descent,
which is maximum-likelihood training; ∂L/∂z_t = softmax(z_t) − onehot(y_t).

Benchmarks: ln V ≈ 4.17 for V = 65 is the loss of a uniform guess; anything
clearly above it at the start indicates a badly scaled initialisation. A
trained character bigram reaches about 2.5, a small transformer about 1.5.
Track training and validation loss together; diverging curves mean
overfitting. e^L is the perplexity (2.5 ≈ 12 effective choices).

# Level: expert

<!-- ptf:text v2 -->

Estimate first: a model reaches 1.5 nats per character. How many bits per
character is that, and what perplexity? (About 2.16 bits, perplexity 4.5.)

The per-token loss is the surprisal −ln q(y_t | context) of the real next
token; the training objective is its mean over the data, the empirical
cross-entropy, which training minimises by gradient descent (maximum
likelihood, gradient softmax − onehot). It is unbounded for q → 0, so models
must keep mass on every possible outcome.

Cross-entropy decomposes as H(p, q) = H(p) + KL(p ‖ q): the irreducible
entropy of the data plus the model's excess, so the loss cannot go below the
entropy of the text itself. Reported in bits per character (divide by ln 2)
or as perplexity e^H, it makes models with the same tokenizer comparable;
across tokenizers, normalise per byte. Only held-out loss estimates
generalisation; the gap to training loss measures overfitting. Scaling laws
describe loss as a power law in parameters, data and compute, with the data
entropy as the floor. Low loss does not imply calibrated or truthful outputs
after fine-tuning.

# Misconceptions

- **loss-counts-errors**: Loss is the share of wrong guesses → it measures the probability given to the right answer, so "almost right" is rewarded and confident mistakes are punished hard.
- **zero-probability-ok**: Giving a real outcome 0 % costs only a little → −ln(0) is infinite; a model must keep some probability for everything that can happen.
- **training-loss-enough**: A falling training loss proves the model gets better → only the validation loss on unseen text shows whether it generalises.

# Questions

```ptf-question
{
  "kind": "multiple_choice",
  "id": "loss-meaning",
  "level": "highschool",
  "purpose": "check",
  "objectives": ["surprise"],
  "misconception": "loss-counts-errors",
  "question": "Two models predict the next character. The right character is 'e'. Model A gives 'e' 45 % (but 'a' 50 %), model B gives 'e' 2 %. Which has the lower loss on this character?",
  "options": [
    { "text": "Model A", "correct": true, "feedback": "Right: −ln(0.45) ≈ 0.80 versus −ln(0.02) ≈ 3.91." },
    { "text": "Model B", "correct": false, "feedback": "No. B was far more surprised by the real 'e'." },
    { "text": "Both the same, because both picked the wrong top character", "correct": false, "misconception": "loss-counts-errors", "feedback": "No. The loss looks at the probability of the right answer, not at the top pick." }
  ],
  "explanation": "Cross-entropy rewards giving the right answer a high probability, even if something else was ranked first."
}
```

```ptf-question
{
  "kind": "estimate_number",
  "id": "uniform-loss",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": ["surprise"],
  "question": "A model that knows nothing gives each of 65 characters the same probability. What is its loss per character (−ln of 1/65)?",
  "answer": 4.17,
  "tolerance": 0.3,
  "hints": ["Each character gets the probability 1/65.", "−ln(1/65) is the same as ln 65."], "explanation": "ln 65 ≈ 4.17. This is the baseline every trained model has to beat."
}
```

```ptf-question
{
  "kind": "cloze",
  "id": "loss-cloze",
  "level": "highschool",
  "purpose": "check",
  "objectives": ["surprise"],
  "misconception": "zero-probability-ok",
  "text": "If the model gives the right token 100 %, the loss is {{1}}. If it gives the right token 0 %, the loss is {{2}}.",
  "gaps": [
    { "answer": "0", "accepted": ["zero", "0.0"] },
    { "answer": "infinite", "accepted": ["infinity", "∞", "infinitely large"] }
  ],
  "hints": ["What is −ln 1?", "What happens to −ln p as p gets closer and closer to 0?"], "explanation": "−ln(1) = 0 and −ln(p) grows without bound as p approaches 0."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "overfitting",
  "level": "college",
  "purpose": "transfer",
  "objectives": ["average-loss"],
  "misconception": "training-loss-enough",
  "question": "Training loss keeps falling to 0.9 while validation loss rises from 1.6 to 1.9. What is happening?",
  "options": [
    { "text": "The model is memorising the training text (overfitting)", "correct": true, "feedback": "Right. Stop earlier, add dropout or use more data." },
    { "text": "The model is improving; validation loss lags behind", "correct": false, "misconception": "training-loss-enough", "feedback": "No. Rising validation loss means it gets worse on unseen text." },
    { "text": "The text is too short for the model to learn anything", "correct": false, "feedback": "No. The training loss falls, so the model learns; what it learns does not carry over to new text." }
  ],
  "explanation": "Only held-out data tells you whether the model generalises."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "confident-mistake",
  "level": "college",
  "purpose": "check",
  "objectives": ["surprise", "average-loss"],
  "misconception": "zero-probability-ok",
  "question": "Model A gives the true next token 0.4, model B gives it 0.001 but was right on all other positions. Why can B still end up with the higher average loss?",
  "options": [
    {
      "text": "−ln 0.001 ≈ 6.9 is a huge penalty, and −ln p grows without bound as p → 0",
      "correct": true,
      "feedback": "Right. Confident mistakes are punished hard; one of them can outweigh many good predictions."
    },
    {
      "text": "Because loss counts the number of wrong top guesses",
      "correct": false, "misconception": "loss-counts-errors",
      "feedback": "No. Cross-entropy only looks at the probability of the true token, not at which token was ranked first."
    },
    {
      "text": "It cannot; one position does not change an average",
      "correct": false, "misconception": "zero-probability-ok",
      "feedback": "It can: averages are sensitive to large terms, and −ln p is unbounded."
    }
  ],
  "explanation": "−ln 0.4 ≈ 0.92 versus −ln 0.001 ≈ 6.91. Keeping some probability on every possible token protects against this."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "loss-floor",
  "level": "expert",
  "purpose": "check",
  "objectives": ["average-loss"],
  "misconception": "training-loss-enough",
  "question": "A team's training loss keeps falling, but the validation loss has been flat at 1.6 for a while. What is the best reading?",
  "options": [
    {
      "text": "The model now mostly fits the training set (growing generalisation gap), or validation loss is near the data entropy plus the model's remaining KL",
      "correct": true,
      "feedback": "Right. Only held-out loss measures generalisation; H(p) is a floor no model can beat."
    },
    {
      "text": "The model keeps getting better, because training loss is what matters",
      "correct": false, "misconception": "training-loss-enough",
      "feedback": "No. Training loss can be driven down by memorising."
    },
    {
      "text": "The loss function is broken, cross-entropy should always fall on both",
      "correct": false,
      "feedback": "No. Cross-entropy on unseen data is bounded below by the data entropy and rises with overfitting."
    }
  ],
  "explanation": "H(p, q) = H(p) + KL(p ‖ q); the validation curve shows how much of the KL term is left and when memorising starts."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "loss-goes-down",
  "level": "highschool",
  "purpose": "check",
  "objectives": [
    "average-loss"
  ],
  "misconception": "loss-counts-errors",
  "question": "During training the reported loss drops from 4.2 to 2.5. What does that mean?",
  "options": [
    {
      "text": "On average, the model now gives the real next character a higher probability",
      "correct": true,
      "feedback": "Right. The loss is the average surprise; less surprise means better predictions."
    },
    {
      "text": "The model now makes 2.5 mistakes instead of 4.2",
      "correct": false, "misconception": "loss-counts-errors",
      "feedback": "No. The loss is not a count of mistakes but −ln of the probability for the right answer, averaged."
    },
    {
      "text": "The model has stored more of the training text",
      "correct": false,
      "feedback": "No. Training only adjusts numbers so that real next characters get more probability."
    }
  ],
  "explanation": "Training means making the average of −ln p(correct) over many examples smaller."
}
```

```ptf-question
{
  "kind": "estimate_number",
  "id": "perplexity",
  "level": "expert",
  "purpose": "check",
  "objectives": [
    "surprise"
  ],
  "question": "A character model reaches an average validation loss of 1.48 nats. What is its perplexity, the effective number of characters it is choosing between?",
  "answer": 4.4,
  "tolerance": 0.2,
  "hints": ["Perplexity is e to the power of the loss.", "e^1.48."], "explanation": "Perplexity = e^loss = e^1.48 ≈ 4.4, against 65 for uniform guessing (loss 4.17) and about 12 for a bigram model (loss 2.5)."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "probe-right-more-often",
  "level": "highschool",
  "purpose": "probe",
  "objectives": [
    "surprise"
  ],
  "question": "Model A guesses the right next character 60 % of the time, but when it is wrong it has given the real character almost 0 %. Model B is right 55 % of the time and always leaves the real character at least a few percent. Which one has the lower loss, and why?",
  "options": [
    {
      "text": "B: the loss looks at the probability given to the real character, and a probability near 0 costs very much",
      "correct": true,
      "feedback": "Right. A few very confident mistakes outweigh being right slightly more often."
    },
    {
      "text": "A, because it is right more often",
      "correct": false,
      "misconception": "loss-counts-errors",
      "feedback": "The loss does not count hits. It asks how much probability the real character got."
    },
    {
      "text": "About the same: a few extreme cases do not move an average",
      "correct": false,
      "misconception": "zero-probability-ok",
      "feedback": "They do: −ln p grows without limit as p goes to 0."
    }
  ],
  "explanation": "The loss is −ln of the probability of the real next token. Near 0 it becomes huge, so one confident mistake can cost more than many small ones."
}
```

# Further reading

Optional deep dive after the lesson; the element does not depend on it.

- [Let's build GPT: from scratch, in code, spelled out](https://www.youtube.com/watch?v=kCc8FmEb1nY&t=1320s): the loss of a bigram model before and after training, with the expected value ln 65 (video, 0:22–0:42; college).

# Sources

Grounding: loss and training chapters of [^karpathy-gpt].

[^karpathy-gpt]: Andrej Karpathy, "Let's build GPT: from scratch, in code, spelled out".
