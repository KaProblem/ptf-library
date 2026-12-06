---
type: Learning Element
ptf_version: "0.1"
id: ptf:el/llm-basics/bigram-model
title: A first model that learns
description: The bigram model is a table of scores, one row per token. Training nudges every number a little in the direction that lowers the loss, and generation samples one token at a time from the row of the last token.
lang: en
levels: [highschool, college, expert]
objectives:
  - id: score-table
    text: Explain the bigram model as a table of scores, one row per token.
    criteria:
      highschool: "Says that the model is a table with one row of scores per token and that only the last token chooses the row."
      college: "Describes the table as a V × V matrix of learned logits and counts its parameters."
      expert: "Relates the trained rows to the conditional distribution of the next token and says what loss a converged model reaches and why."
  - id: training-step
    text: "Describe one training step: loss, gradient, a small step, and what the learning rate does."
    criteria:
      highschool: "Puts the parts of a step in order (loss, direction, small step) and says what a too small and a too large learning rate do."
      college: "Writes the loop (logits, loss, backward, optimizer step) and explains the learning rate as the size of the update."
      expert: "Gives the gradient of the loss with respect to the logits (softmax − one-hot) and reasons about what one update changes."
  - id: generation
    text: Explain how the model generates text one token at a time.
    criteria:
      highschool: "Describes the loop: take the row of the last token, turn scores into probabilities, draw one token, append, repeat."
      college: "Writes the generation loop with softmax and sampling at the last position."
      expert: "Explains generation as sampling from P(next | last token) and why the samples show no structure beyond pairs."
terms:
  introduces: [bigram model, training step, gradient, learning rate, generation, greedy decoding]
  requires: [token, logit, softmax, sampling, loss]
tags: [llm, bigram, training-loop, gradient-descent, learning-rate, generation]
about:
  - wikidata: Q2773912
    label: bigram
  - wikidata: Q1199743
    label: gradient descent
  - wikidata: Q65121812
    label: learning rate
requires:
  - ptf:el/llm-basics/cross-entropy
leads_to:
  - ptf:el/llm-basics/causal-mask
duration_min: { highschool: 20, college: 25, expert: 15 }
simulators:
  - ref: ptf:sim/untrained-table@^1.0.0
    station: untrained-table
    levels: [highschool, college, expert]
    role: explore
    note: "College and above: the table is `nn.Embedding(vocab_size, vocab_size)`; looking up row i equals multiplying a one-hot vector by the table."
    use_when: "the learner needs to see that the model is just a table lookup, one row per token"
  - ref: ptf:sim/one-training-step@^1.0.0
    station: one-training-step
    levels: [highschool, college, expert]
    role: explore
    note: "College and above: the step on the scores is −learning rate · (p − 1) for the right character and −learning rate · p for every other one."
    use_when: "the learner cannot picture what one gradient step changes; only after gradient and learning rate have been introduced"
  - ref: ptf:sim/learning-rate-race@^1.0.0
    station: learning-rate-race
    levels: [highschool, college, expert]
    role: practice
    note: "College and above: connect it to the loop in the code lab (logits and loss, backward, optimizer step)."
    use_when: "the learner should compare learning rates that are too small, good and too large, after hearing what the learning rate is"
  - ref: ptf:sim/dice-text@^1.0.0
    station: dice-text
    levels: [highschool, college, expert]
    role: practice
    note: "The model in it was made by counting pairs; a trained bigram table approaches the same probabilities. Skip it if the learner did it in the softmax step."
    use_when: "the learner wants to see text come out of such a table, one character at a time"
  - ref: ptf:sim/pair-count-table@^1.0.0
    station: pair-count-table
    levels: [highschool, college, expert]
    role: explore
    note: "The hand-made table holds counts; the bigram model has the same shape but holds learned scores. Say the difference."
    use_when: "the learner cannot picture a table with one row per token and one column per next token; filling one by hand makes the shape concrete"
code:
  - ref: ptf:code/gpt-from-scratch@^1.0.0
    step: bigram
    levels: [college, expert]
    note: Run it, compare the loss before training with ln 65, then try a learning rate that is far too large.
sources:
  - id: karpathy-gpt
    resource: https://www.youtube.com/watch?v=kCc8FmEb1nY
    title: "Andrej Karpathy: Let's build GPT: from scratch, in code, spelled out"
generated: { by: claude/opus, at: 2026-10-26T14:30:00Z }
status: draft
version: 0.8.0
license: CC-BY-SA-4.0
---

# Introduction

- This is the first model that actually learns.
- It is tiny, a table, but training and generating work exactly as in a large model.
- Afterwards the learner can describe a training step and how text is generated.

# Core

The simplest language model is a table: one row per token, and in each row
a score for every token that could come next. Softmax turns a row into
probabilities. Training repeats three moves many times: measure the loss on
a batch of examples, work out for every number in the table which direction
would lower that loss (the gradient), and move every number a small step
that way. To write, the model takes the row of the last token, samples one
token, appends it and repeats.

# Key facts

- Table size: vocabulary × vocabulary. With 65 characters that is 65 × 65 = 4,225 numbers, all the model has. In code it is `nn.Embedding(vocab_size, vocab_size)`: looking up row i gives the logits for "what follows token i".
- If all scores were equal, every token would get 1/65 and the loss would be −ln(1/65) = ln 65 ≈ 4.17. With random initial scores (the default for `nn.Embedding`) the model is confidently wrong in places and starts higher, about 4.7. A trained bigram model on Shakespeare reaches about 2.5.
- One training step: forward pass (logits and loss), backward pass (`loss.backward()` computes the gradient of the loss with respect to every parameter), update (`optimizer.step()`). The optimizer used here is AdamW, a refined version of "subtract learning rate × gradient".
- For softmax with cross-entropy, the gradient on score j is p_j − 1 for the correct token and p_j for every other token: the right answer is pushed up, the others are pushed down in proportion to how much the model believed in them.
- Learning rate: too small and training crawls; too large and the loss jumps around or blows up. Typical values: 1e-2 for the tiny bigram model, 1e-3 to 3e-4 for small transformers.
- The loss is estimated by averaging over many batches (for example 200), because a single batch is noisy. Training and validation loss are reported separately.
- Generation: crop the context, take the logits at the last position, softmax, sample with `torch.multinomial`, append, repeat. Sampling instead of always taking the maximum keeps the text varied.
- A bigram model only ever sees one token. It learns which pairs are common but can never know which word or sentence it is in. Every later step of the path is about looking further back.

# Level: highschool

<!-- ptf:text v3 -->

Picture the simplest possible language model, the **bigram model**: a table
with one row for every character and, in each row, a score (a logit) for
every character that could come next. Look up two rows of a fresh table (in a tiny alphabet of five
characters): every row says the same thing, 20 % for everything, because
softmax turns equal scores into equal shares. The model knows nothing yet.

Now take one example from the text: after "b" comes "a". The model gave
"a" only 20 %, so it was quite surprised; its loss is about 1.6. A training
step nudges the numbers in the row of "b": the score for "a" goes up a bit,
the scores for the others go down a bit. Press the button a few times and
"a" climbs to 50 %, 70 %, 90 %.

Each **training step** has the same three moves: measure the loss, work out
in which direction each number should move to lower it (that direction is
the **gradient**), and move it a small step that way. How big that step is
is set by one number, the **learning rate**. It is the size of each step,
not the number of steps. Real training
does this for all examples at once, again and again.

Now predict, before you try it: with a tiny learning rate, and with a huge
one, what does the loss do over many steps? Tiny steps learn, but painfully
slowly. Huge steps overshoot: the model swings from one extreme to the other
and the loss jumps around. In between, the loss drops quickly and then
flattens out.

Where does it flatten? At the point where the table matches how often each
pair really occurs. That is all this model can ever learn. Writing text,
called **generation**, takes the row of the last character, samples the
next one and repeats; always taking the most likely character instead,
called greedy decoding, gets stuck in loops. Let it write and you see why that is not enough: "anana nd ba", pieces that look right,
but no words. It forgets everything except the last character.

# Level: college

<!-- ptf:text v3 -->

The bigram model is a table of logits, one row per token. A training step
computes the loss, its gradient with respect to every logit (the direction
in which the loss grows), and moves every logit a small step against it; the
learning rate scales that step.
For softmax with cross-entropy the gradient is simple: the correct
character's logit gains learning rate × (1 − p), every other character's
loses learning rate × p.

Predict before you open the nudge station: which wrong character is pushed
down hardest in one step? Then read the score changes under each bar. It is
the one the model believed in most, which is why confident wrong answers
are corrected hardest.

In code, the model is `nn.Embedding(65, 65)`. A batch of shape (B, T) is
looked up to give logits (B, T, 65); for the loss you flatten to (B·T, 65)
and (B·T,) and call `F.cross_entropy`. The training loop is four lines:
`logits, loss = model(xb, yb)`, `optimizer.zero_grad()`, `loss.backward()`,
`optimizer.step()`. The learning rate scales every step: too small and the
loss crawls, too large and it overshoots and oscillates. Before training the loss is about 4.7, a little worse than
uniform guessing (ln 65 ≈ 4.17) because the random initial scores are
confidently wrong in places; after a few thousand steps it settles around 2.5.

Generation reuses the same forward pass: keep only the logits of the last
position, apply softmax, draw with `torch.multinomial`, append. Note that
the bigram model ignores everything except the last token, even though we
feed it the whole sequence. That waste is the starting point for attention.

# Level: expert

<!-- ptf:text v3 -->

The bigram model is a V × V matrix W of learned logits, trained by gradient
descent: each training step follows the negative gradient of the mean
cross-entropy, scaled by the learning rate; generation samples from the row
of the last token. Predict first: to what loss does a converged character
bigram model converge on Shakespeare, and what quantity of the data is
that? (About 2.5 nats: the conditional entropy of the next character given
the current one.)

In detail, W is a V × V matrix of logits; row x_t gives softmax(W[x_t]) as
P(x_{t+1} | x_t). One training step evaluates the mean cross-entropy on a
batch of (B, T) positions, backpropagates (per row the gradient is
softmax − onehot, so the target gains lr · (1 − p) and every other token
loses lr · p under plain SGD) and updates W with AdamW. The objective is
convex per row, so with a sensible learning rate it reaches the
maximum-likelihood estimate, the normalised pair counts; too small a rate
crawls, too large overshoots a well-conditioned problem and oscillates.
Generation feeds the last token's row through softmax, samples with
temperature, appends and repeats, so the model is a first-order Markov chain
that ignores all earlier context.

The setup is the scaffold for everything that follows: the same data
pipeline, loss, optimizer, evaluation (averaged train/val loss) and sampling
loop stay unchanged while the model in the middle grows from a lookup table
into a transformer. Ask the learner to predict which lines of the training
script will change when attention is added: only the model class.

# Misconceptions

- **training-stores-text**: Training stores the examples so the model can look them up later → training only adjusts numbers (parameters); the text itself is not kept anywhere.
- **one-step-learns**: One training step sets the right answer to 100 % → each step is a small nudge; it takes many steps over many examples.
- **bigger-lr-faster**: A larger learning rate always learns faster → beyond a point, steps overshoot and the loss jumps around or diverges.
- **sampling-is-error**: Sampling is a flaw; the model should always take the most likely token → always taking the maximum makes text repetitive; sampling is deliberate.
- **bigram-sees-context**: Feeding the whole sequence means the bigram model uses it → it only ever looks at the last token.

# Questions

```ptf-question
{
  "kind": "multiple_choice",
  "id": "what-training-changes",
  "level": "highschool",
  "purpose": "check",
  "objectives": ["training-step"],
  "misconception": "training-stores-text",
  "question": "What does one training step change?",
  "options": [
    { "text": "Every number in the table moves a little, in the direction that lowers the loss", "correct": true, "feedback": "Right. Training only ever adjusts the parameters." },
    { "text": "The model stores the example so it can look it up later", "correct": false, "misconception": "training-stores-text", "feedback": "No. The model never stores text, only its numbers." },
    { "text": "The right answer is set to 100 %", "correct": false, "misconception": "one-step-learns", "feedback": "No. It is a small nudge, not a jump." }
  ],
  "explanation": "A training step is: measure the loss, compute the direction that lowers it, move every parameter a little that way."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "learning-rate",
  "level": "highschool",
  "purpose": "check",
  "objectives": ["training-step"],
  "misconception": "bigger-lr-faster",
  "question": "With a very large learning rate, the loss goes 1.6, 0.8, 1.4, 1.2, 0.7, 1.3 … What is happening?",
  "options": [
    { "text": "The steps overshoot: the model swings past the good values again and again", "correct": true, "feedback": "Right. Smaller steps would settle." },
    { "text": "The model is learning especially fast", "correct": false, "misconception": "bigger-lr-faster", "feedback": "No. A good run falls and flattens; this one jumps." },
    { "text": "The text is too short", "correct": false, "feedback": "No. The same text trains smoothly with a smaller learning rate." }
  ],
  "explanation": "Too large a learning rate makes training unstable; too small makes it slow."
}
```

```ptf-question
{
  "kind": "estimate_number",
  "id": "initial-loss",
  "level": "college",
  "purpose": "check",
  "objectives": ["training-step"],
  "question": "A freshly initialised bigram model on a vocabulary of 65 characters gives every character roughly the same probability. What loss do you expect before training?",
  "answer": 4.17,
  "tolerance": 0.3,
  "hints": ["With 65 equally likely characters, which probability does the right one get?", "The loss is −ln of that probability: −ln(1/65) = ln 65."], "explanation": "−ln(1/65) = ln 65 ≈ 4.17. If your untrained model is far above this, its initial scores are too large and it is confidently wrong."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "gradient-sign",
  "level": "college",
  "purpose": "transfer",
  "objectives": ["training-step"],
  "question": "For one example, the model gives the correct token 30 % and a wrong token 60 %. With learning rate 1, how does the wrong token's score change in one plain gradient step?",
  "options": [
    { "text": "It goes down by 0.6", "correct": true, "feedback": "Right. The gradient on a wrong token is its probability p = 0.6; the step subtracts it." },
    { "text": "It goes down by 0.3", "correct": false, "feedback": "No. 0.3 is the correct token's probability; the wrong token's own probability decides." },
    { "text": "It does not change; only the correct token's score moves", "correct": false, "feedback": "No. Every score in the row moves; the correct one goes up by 1 − 0.3 = 0.7." }
  ],
  "explanation": "∂L/∂z_j = p_j − y_j: wrong tokens are pushed down in proportion to how much the model believed in them."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "bigram-limit",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": ["score-table"],
  "misconception": "bigram-sees-context",
  "question": "A trained bigram model writes 'anana nd ba'. What keeps it from writing real words?",
  "options": [
    { "text": "It only sees the last character, so it cannot know where in a word it is", "correct": true, "feedback": "Right. Seeing further back is what attention adds." },
    { "text": "It has not been trained long enough", "correct": false, "misconception": "bigram-sees-context", "feedback": "No. Once the loss has flattened, more training does not help this model." },
    { "text": "Sampling adds errors; it should always take the most likely character", "correct": false, "misconception": "sampling-is-error", "feedback": "No. Always taking the maximum gives endless repetition instead." }
  ],
  "explanation": "The bigram model's whole knowledge is 'what usually follows this one character'."
}
```

```ptf-question
{
  "kind": "cloze",
  "id": "loop-cloze",
  "level": "college",
  "purpose": "check",
  "objectives": ["training-step"],
  "text": "One training step: compute logits and loss, call loss.{{1}}() to get the gradients, then optimizer.{{2}}() to update the parameters.",
  "gaps": [
    { "answer": "backward" },
    { "answer": "step" }
  ],
  "hints": ["One call sends the loss backwards through the model to get the gradients; the other lets the optimizer take one update."], "explanation": "Forward, backward, step; zero_grad clears the old gradients before the next backward pass."
}
```

```ptf-question
{
  "kind": "free_text",
  "id": "bigram-optimum",
  "level": "expert",
  "purpose": "check",
  "objectives": ["training-step", "score-table"],
  "misconception": "bigger-lr-faster",
  "question": "A bigram model is trained with plain SGD on a fixed corpus. What does it converge to, and why does a very large learning rate not get there faster?",
  "rubric": [
    "The rows of softmax(W) converge to the normalised pair counts (maximum-likelihood estimate)",
    "The loss converges to the conditional entropy H(x_{t+1} | x_t) of the data",
    "The per-row objective is convex, so a suitable rate reaches the optimum",
    "A too large rate overshoots and oscillates or diverges instead of converging"
  ],
  "sample_answer": "Each row's softmax converges to the empirical next-token frequencies after that token, and the loss to the conditional entropy given one token. The objective is convex per row, but a too large step overshoots the minimum and oscillates, so it converges slower or not at all.",
  "explanation": "The bigram optimum is known in closed form (the counts), which makes it a good test for the training loop."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "what-the-model-is",
  "level": "highschool",
  "purpose": "check",
  "objectives": [
    "score-table"
  ],
  "misconception": "training-stores-text",
  "question": "A bigram model works with 65 different characters. What is the whole model?",
  "options": [
    {
      "text": "A table of 65 × 65 scores: one row for each character, saying how likely each character is to follow it",
      "correct": true,
      "feedback": "Right. Looking up the row of the current character gives the scores for the next one."
    },
    {
      "text": "A copy of the training text that it searches for matches",
      "correct": false, "misconception": "training-stores-text",
      "feedback": "No. The text is not kept; only the scores in the table are."
    },
    {
      "text": "A list of the 65 characters and how often each one occurs",
      "correct": false,
      "feedback": "That would ignore which character came before. The bigram model has one row per current character."
    }
  ],
  "explanation": "4,225 numbers, nothing else. Softmax turns a row into probabilities for the next character."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "how-it-writes",
  "level": "highschool",
  "purpose": "check",
  "objectives": [
    "generation"
  ],
  "misconception": "sampling-is-error",
  "question": "How does a trained bigram model write a line of text?",
  "options": [
    {
      "text": "It looks up the row of the last character, turns it into probabilities, draws the next character at random with them, appends it and repeats",
      "correct": true,
      "feedback": "Right. One character at a time, each drawn from the row of the one before."
    },
    {
      "text": "It picks a whole word that often follows the previous word",
      "correct": false,
      "feedback": "No. A character bigram model only knows pairs of characters, not words."
    },
    {
      "text": "It always takes the most likely next character",
      "correct": false, "misconception": "sampling-is-error",
      "feedback": "That would give the same text every time and get stuck in loops; the model draws at random with the probabilities."
    }
  ],
  "explanation": "Generation is a loop: look up, softmax, sample, append. Because it samples, the text is different every time."
}
```

```ptf-question
{
  "kind": "estimate_number",
  "id": "parameter-count",
  "level": "college",
  "purpose": "check",
  "objectives": [
    "score-table"
  ],
  "question": "How many parameters does a character bigram model have for a vocabulary of V = 65 (nn.Embedding(V, V))?",
  "answer": 4225,
  "tolerance": 0,
  "hints": ["nn.Embedding(V, V) is a table with V rows and V columns.", "65 · 65."], "explanation": "One row of V logits for each of the V tokens: 65 × 65 = 4,225. Row i, after softmax, is the distribution over what follows token i."
}
```

```ptf-question
{
  "kind": "cloze",
  "id": "generate-cloze",
  "level": "college",
  "purpose": "check",
  "objectives": [
    "generation"
  ],
  "misconception": "sampling-is-error",
  "text": "To generate, take the logits at the {{1}} position, turn them into probabilities with {{2}}, draw the next token with torch.{{3}}, append it and repeat.",
  "gaps": [
    {
      "answer": "last",
      "accepted": [
        "final",
        "latest"
      ]
    },
    {
      "answer": "softmax",
      "accepted": [
        "F.softmax",
        "torch.softmax"
      ]
    },
    {
      "answer": "multinomial",
      "accepted": [
        "multinomial()"
      ]
    }
  ],
  "hints": ["Which position's logits predict the token that comes after the text so far?", "Scores become probabilities with the function from the softmax step; PyTorch draws from them with a function named after the multinomial distribution."], "explanation": "Only the last position predicts the next token. Sampling with multinomial instead of argmax keeps the text varied."
}
```

```ptf-question
{
  "kind": "free_text",
  "id": "greedy-bigram",
  "level": "expert",
  "purpose": "check",
  "objectives": [
    "generation"
  ],
  "misconception": "sampling-is-error",
  "question": "A trained bigram model generates with greedy decoding (always the argmax). Describe the output and explain why sampling gives text with the right letter-pair statistics but still no words.",
  "rubric": [
    "Greedy: each token always maps to the same next token",
    "So the output soon enters a fixed cycle (e.g. 'the the the')",
    "Sampling reproduces the learned conditional distribution of pairs",
    "With only one token of context it cannot keep track of words, so pairs are right but words are not"
  ],
  "sample_answer": "With argmax, each character has exactly one successor, so after at most V steps the text repeats a fixed cycle. Sampling draws from p(next | current), which matches the corpus' pair frequencies, so the letter pairs look right; but because the model sees only one character, nothing ties a sequence of pairs into a real word.",
  "explanation": "Generation quality is limited by the context the model sees; every later step of the path adds more context."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "probe-the-quee",
  "level": "highschool",
  "purpose": "probe",
  "objectives": [
    "score-table",
    "generation"
  ],
  "question": "A trained bigram model is given the text \"The quee\". What does it base the next character on?",
  "options": [
    {
      "text": "Only on the last \"e\": it takes the row of scores that belongs to \"e\"",
      "correct": true,
      "feedback": "Right. Everything before the last character is ignored."
    },
    {
      "text": "On the whole text \"The quee\", so it will most likely write \"n\"",
      "correct": false,
      "misconception": "bigram-sees-context",
      "feedback": "It cannot use the whole text; it only looks at the last character."
    },
    {
      "text": "On a search for \"The quee\" in the training text",
      "correct": false,
      "misconception": "training-stores-text",
      "feedback": "The model has no copy of the text, only a table of numbers."
    }
  ],
  "explanation": "A bigram model is a table: the last character chooses a row, and the row holds a score for every possible next character."
}
```

```ptf-question
{
  "kind": "free_text",
  "id": "transfer-next-two",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": [
    "generation"
  ],
  "question": "A trained bigram model has written \"th\" so far. Describe step by step how the next two characters come about.",
  "rubric": [
    "Takes the row of scores of the last character only (\"h\")",
    "Turns the scores into probabilities",
    "Draws one character from them instead of always taking the top one",
    "Appends it and repeats with the new last character"
  ],
  "sample_answer": "The model takes the row of scores for \"h\", turns it into probabilities and draws one character, say \"e\". It appends the \"e\" and does the same again with the row for \"e\". The \"t\" plays no part any more.",
  "explanation": "Generation is the same small loop for every character: row of the last character, probabilities, draw, append."
}
```

# Examples

The training loop of the bigram model in PyTorch:

```python
model = BigramLanguageModel(vocab_size)          # nn.Embedding(65, 65) inside
optimizer = torch.optim.AdamW(model.parameters(), lr=1e-2)
for step in range(3000):
    xb, yb = get_batch("train")                  # (B, T) inputs and targets
    logits, loss = model(xb, yb)                 # loss starts near 4.7
    optimizer.zero_grad(set_to_none=True)
    loss.backward()
    optimizer.step()                             # loss ends near 2.5
```

# Further reading

Optional deep dive after the lesson; the element does not depend on it.

- [Let's build GPT: from scratch, in code, spelled out](https://www.youtube.com/watch?v=kCc8FmEb1nY&t=1320s): building, training and sampling the bigram model in PyTorch (video, 0:22–0:42; college).
- [The spelled-out intro to neural networks and backpropagation](https://www.youtube.com/watch?v=VMj-3S1tku0): what `loss.backward()` computes, built from scratch (video, about 2.5 hours; college).

# Sources

Grounding: bigram model and training loop chapters of [^karpathy-gpt].

[^karpathy-gpt]: Andrej Karpathy, "Let's build GPT: from scratch, in code, spelled out".
