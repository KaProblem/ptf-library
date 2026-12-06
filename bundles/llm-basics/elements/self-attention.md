---
type: Learning Element
ptf_version: "0.1"
id: ptf:el/llm-basics/self-attention
title: Self-attention
description: Each token sends a query, offers a key and hands over a value; query-key dot products decide how much of each earlier token's value it collects.
lang: en
levels: [child, highschool, college, expert]
objectives:
  - id: query-key-value
    text: Explain query, key and value and how their match decides what a token collects.
    criteria:
      child: "Says that each word asks a question, earlier words hold up signs, and a good fit means listening closely."
      highschool: "Names query, key and value and works out which token gets the most weight in a tiny example."
      college: "Writes the attention formula and explains each step, including the mask and the scaling by 1/√d."
      expert: "Derives why unscaled dot products saturate the softmax and names what variants change."
  - id: learned-attention
    text: Explain why attention is learned from data and does not just look at the nearest word.
    criteria:
      child: "Explains with a sentence why a word may listen to a word far away, and that nobody wrote a rule for it."
      highschool: "Explains that the weights come from learned matches, not from distance or hand-written rules."
      college: "Says which matrices are learned and why attention needs position embeddings to know the order."
      expert: "Explains attention as content-addressed routing that cannot see order without position information."
terms:
  introduces: [self-attention, query, key, value vector, attention weight, position embedding]
  requires: [token, causal mask, softmax]
tags: [llm, attention, transformer, query, key, value]
about:
  - wikidata: Q103701642
    label: attention
requires:
  - ptf:el/llm-basics/causal-mask
leads_to:
  - ptf:el/llm-basics/transformer-block
duration_min: { child: 10, highschool: 20, college: 30, expert: 20 }
simulators:
  - ref: ptf:sim/who-does-she-mean@^1.0.0
    station: who-does-she-mean
    levels: [child, highschool, college, expert]
    role: explore
    note: "Start here. Most learners pick a nearby word; that is the hook for \"attention goes by meaning, not by distance\". The pattern shown is illustrative, not from a trained model."
    use_when: "the learner should guess which earlier word matters before any mechanics"
  - ref: ptf:sim/query-meets-key@^1.0.0
    station: query-meets-key
    levels: [highschool, college, expert]
    role: practice
    note: "College and above: the score is the dot product q·k, and the weights are softmax over the scores of the positions up to the current one; in code `wei = q @ k.transpose(-2, -1)`. The length of the query acts like an inverse temperature."
    use_when: "the learner asks how a word finds the word it should listen to, or how an attention weight is computed"
  - ref: ptf:sim/value-message@^1.0.0
    station: value-message
    levels: [highschool, college, expert]
    role: explore
    note: "College and above: the output is the weighted sum of the value vectors, `out = wei @ v`; key and value are two different learned projections of the same token."
    use_when: "the learner understands the weights but not what is passed on, or mixes up key and value"
  - ref: ptf:sim/word-order-blind@^1.0.0
    station: word-order-blind
    levels: [highschool, college, expert]
    role: explore
    note: "Expert: attention is a set operation, so without positions the output at the last token is invariant to permutations of the earlier ones; the course model adds a learned position embedding to the token embedding."
    use_when: "the learner asks how the model knows the order of the words"
  - ref: ptf:sim/why-scale-scores@^1.0.0
    station: why-scale-scores
    levels: [college, expert]
    role: explore
    note: "Optional deepening. For random unit-variance vectors of size d the dot product has variance d; dividing by √d brings it back to 1 so that softmax does not saturate at initialisation."
    use_when: "the learner wonders why the scores are divided by √d"
code:
  - ref: ptf:code/gpt-from-scratch@^1.0.0
    step: self-attention
    levels: [college, expert]
    note: Try --no-mask and explain why the loss drops while the text gets worse.
media:
  - id: attention-weights
    kind: video
    title: "Self-attention: who does \"it\" listen to?"
    src: media/attention-weights.mp4
    sha256: 28d8375814a70e8f8d65cd72b82c37281138bd25f403dfa612f111fa1d021478
    bytes: 332946
    duration_s: 24.5
    transcript: media/attention-weights.vtt
    language: en-GB
    generator: { tool: manim-community 0.22.1, script: media/src/llm_basics_clips.py }
    license: CC-BY-SA-4.0
    objectives: [query-key-value]
    levels: [highschool, college]
    use_when: After the learner has guessed which earlier word "it" should listen to, to see query, key, softmax and the weighted sum in one go.
  - id: attention-weights-de
    kind: video
    title: "Self-Attention: auf wen hört „er“?"
    src: media/attention-weights.de.mp4
    sha256: 9b00d439ae77251fa3b444c14973a7af63350c74ab37f07d9690e8b48887be60
    bytes: 335709
    duration_s: 24.5
    transcript: media/attention-weights.de.vtt
    language: de
    generator: { tool: manim-community 0.22.1, script: media/src/llm_basics_clips.py }
    license: CC-BY-SA-4.0
    objectives: [query-key-value]
    levels: [highschool, college]
    use_when: Same clip in German. After the learner has guessed which earlier word "it" should listen to, to see query, key, softmax and the weighted sum in one go.
sources:
  - id: karpathy-gpt
    resource: https://www.youtube.com/watch?v=kCc8FmEb1nY
    title: "Andrej Karpathy: Let's build GPT: from scratch, in code, spelled out"
  - id: vaswani
    resource: https://arxiv.org/abs/1706.03762
    title: "Vaswani et al.: Attention Is All You Need"
generated: { by: claude/opus, at: 2026-10-26T13:30:00Z }
status: draft
version: 0.8.0
license: CC-BY-SA-4.0
---

# Introduction

- In "the animal did not cross the street because it was tired", what does "it" mean?
- Self-attention is how a model lets each word look for the words that matter to it.
- Afterwards the learner can explain query, key and value and why the weights are learned.

# Core

Every token produces three vectors from its own content: a query ("what am I
looking for?"), a key ("what do I offer?") and a value ("what I pass on if
chosen"). A token's query is compared with the keys of itself and all
earlier tokens; the better they match, the more of that token's value it
collects. The weights are learned, so the model decides from data which
tokens matter to which.

# Key facts

- Per head: q = x W_Q, k = x W_K, v = x W_V, with x the token's vector (token embedding + position embedding) and head size d (e.g. 16).
- Scores = q · k for every pair; shape (T × T) per sequence. Then causal mask (−∞ for the future), softmax per row, output = weights · V.
- Full formula: Attention(Q, K, V) = softmax(Q Kᵀ / √d + mask) V.
- Scaling by 1/√d: for random unit-variance q and k the dot product has variance d; dividing by √d brings it back to 1, so the softmax stays soft at initialisation instead of becoming one-hot.
- Attention is a communication mechanism on a directed graph: in a decoder, token t receives from tokens 1…t.
- Attention acts on a set: it has no built-in notion of order. Position embeddings added to x give the tokens their positions.
- Batch elements never communicate; attention runs inside each sequence.
- Self-attention: Q, K, V all come from the same tokens. Cross-attention: Q from one sequence, K and V from another (e.g. the encoder in translation).
- Measured effect in a small character model on Shakespeare: one attention head lowers the validation loss from about 2.5 (bigram) to about 2.4.

# Level: child

<!-- ptf:text v1 -->

Read this: "The cat drinks milk because she is thirsty." Who is "she"? You
knew at once: the cat, not the milk. To understand "she", you looked back
and picked the word that helps most.

A language model has to do the same thing, but nobody tells it which word
to look at. So every word gets to ask a little question, like "Who is the
one doing something here?", and every earlier word holds up a little sign
saying what it is, like "I am an animal" or "I am a drink". When a question
and a sign fit together well, the word listens closely to that word and
takes over some of its information. "She" listens mostly to "cat", and now
knows it is about an animal.

# Level: highschool

<!-- ptf:text v1 -->

Before reading on, guess: in "The cat drinks milk because she is thirsty",
which earlier word should "she" pay most attention to? Most people say
"cat", and a trained model does the same, even though "milk" is closer.

Here is how the model does it. Each word turns into three short lists of
numbers (vectors). The query says what the word is looking for, the key says
what it has to offer, and the value is what it hands over. For "she", the
model multiplies its query with the key of every earlier word and adds up
the products (a dot product). A big result means a good match. Softmax turns
these scores into percentages, for example 62 % "cat", 14 % "milk", and a
little for the rest. Finally "she" collects a weighted mix of the values:
62 % of what "cat" hands over, 14 % of what "milk" hands over, and so on.

Nobody programs these vectors. They come from learned numbers, and training
adjusts them until the predictions of the next word get better.

# Level: college

<!-- ptf:text v2 -->

Guess first: in "The cat drinks milk because she is thirsty", should "she"
attend most to "cat" or to the nearer "milk"? A trained head picks "cat",
so the weights cannot come from distance.

Each token's vector x (token embedding + position embedding) is projected
three ways: the query q = x W_Q ("what am I looking for?"), the key
k = x W_K ("what do I offer?") and the value v = x W_V ("what I pass on").
For a sequence X ∈ ℝ^(T×C), a head computes Q, K, V ∈ ℝ^(T×d). The affinity
matrix Q Kᵀ (T × T) replaces the zero scores of the causal average; after
scaling by 1/√d, masking s > t with −∞ and a row-wise softmax, the output is
A V: each token collects a weighted mix of values, with weights set by how
well its query matches each key. The key only decides the match; the value
is what is passed on. W_Q, W_K and W_V are learned by backpropagation like
any other parameter, so which tokens matter to which is learned from data.
In PyTorch: `wei = q @ k.transpose(-2, -1) * d**-0.5`, mask, softmax,
`out = wei @ v`.

Three properties are worth stating. First, attention has no notion of
position: permuting the visible tokens permutes nothing in the aggregate, so
position embeddings are added to the token embeddings. Second, the sequences
in a batch are independent pools; batched matmuls just run them in parallel.
Third, removing the mask gives an encoder head (every token attends to every
token), and taking K and V from another sequence gives cross-attention.

# Level: expert

<!-- ptf:text v2 -->

Before reading: with d = 64 and unit-variance q and k, what is the standard
deviation of q · k, and what does that do to an unscaled softmax? (8; the
softmax saturates.)

A head is a content-addressed soft lookup: Attention(Q, K, V) =
softmax(Q Kᵀ / √d + M) V with Q = X W_Q, K = X W_K, V = X W_V and M the
causal mask. Query-key dot products decide the weights, values are what is
aggregated, and all three projections are learned end to end, so the
routing between tokens is data-dependent rather than positional or hand
written. The 1/√d factor keeps the logit variance near 1 under unit-variance
initialisation; without it the softmax saturates, gradients vanish and heads
collapse to attending to a single token. Attention is permutation-
equivariant, so order comes only from position information, and its cost is
O(T² d) per head.

Variants change each ingredient: relative and rotary position encodings
replace absolute embeddings; multi-query and grouped-query attention share K
and V across heads to shrink the KV cache; FlashAttention fuses masking and
softmax into a tiled kernel to avoid materialising T × T; sparse,
sliding-window and linear attention trade expressivity for sub-quadratic
cost. Interpretability work finds recurring head types such as
previous-token heads and induction heads, which together implement
in-context copying.

# Misconceptions

- **attention-is-nearest**: A word mostly attends to the words right next to it → attention weights depend on learned query-key matches, not on distance.
- **attention-is-programmed**: People write rules telling the model which word relates to which → W_Q, W_K and W_V are learned from data like every other parameter.
- **attention-sees-future**: Attention can look at later words → in a decoder the causal mask blocks them.
- **attention-knows-order**: Attention automatically knows where each token is → it works on a set; order comes only from added position embeddings.
- **batch-elements-interact**: Tokens from different sequences in a batch attend to each other → each sequence is a separate pool.
- **key-equals-value**: The key is what gets passed on → the key only determines the match; the value is what is aggregated.

# Questions

```ptf-question
{
  "kind": "multiple_choice",
  "id": "who-is-she",
  "level": "child",
  "purpose": "warmup",
  "misconception": "attention-is-nearest",
  "question": "\"The cat drinks milk because she is thirsty.\" Which word should \"she\" listen to most?",
  "options": [
    { "text": "cat", "correct": true, "feedback": "Yes! The cat is thirsty, so \"she\" means the cat." },
    { "text": "milk", "correct": false, "feedback": "Milk is close by, but milk is not thirsty." },
    { "text": "because", "correct": false, "misconception": "attention-is-nearest", "feedback": "\"because\" connects the parts, but it does not tell us who \"she\" is." }
  ],
  "explanation": "The closest word is not always the most important one. Attention lets each word pick the words that help it most."
}
```

```ptf-question
{
  "kind": "cloze",
  "id": "qkv-roles",
  "level": "highschool",
  "purpose": "check",
  "objectives": ["query-key-value"],
  "misconception": "key-equals-value",
  "text": "The {{1}} says what a token is looking for, the {{2}} says what a token offers, and the {{3}} is what it passes on when it is chosen.",
  "gaps": [
    { "answer": "query", "accepted": ["Query", "q"] },
    { "answer": "key", "accepted": ["Key", "k"] },
    { "answer": "value", "accepted": ["Value", "v"] }
  ],
  "hints": ["Think of a search: what you type in, how a page is labelled, and what the page contains."], "explanation": "Query and key decide how much attention; the value is the content that flows."
}
```

```ptf-question
{
  "kind": "calculation_steps",
  "id": "tiny-attention",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": ["query-key-value"],
  "title": "One attention step by hand",
  "intro": "The query of the current token is q = (1, 0). Three visible tokens have keys k1 = (2, 0), k2 = (0, 1), k3 = (1, 1). The vectors have d = 2 numbers, so the scores are divided by √2 ≈ 1.41 before the softmax.",
  "columns": ["Token", "q · k", "q · k / √2", "e^(score)", "Weight"],
  "rows": [["1", "2", "1.41", "4.11", "4.11 / 7.14 = 0.576"], ["2", "0", "0.00", "1.00", "1.00 / 7.14 = 0.140"], ["3", "1", "0.71", "2.03", "2.03 / 7.14 = 0.284"]],
  "result": { "label": "Most attention goes to", "value": "token 1 (57.6 %)" },
  "hints": ["A score is q · k: multiply matching entries and add. q = (1, 0) simply picks the first entry of each key.", "The scores are 2, 0 and 1; divide them by 1.41, then apply softmax."], "explanation": "Dot product, scale by 1/√d, softmax, done. The output is then 0.576·v1 + 0.140·v2 + 0.284·v3. Without the scaling the weights would be 0.665, 0.090 and 0.245: dividing by √d makes the softmax softer, which is exactly its job."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "dog-bites-man",
  "level": "college",
  "purpose": "check",
  "objectives": ["learned-attention"],
  "misconception": "attention-knows-order",
  "question": "Without position embeddings, what does the final token of \"dog bites man .\" receive compared with \"man bites dog .\"?",
  "options": [
    { "text": "Exactly the same vector", "correct": true, "feedback": "Right. The visible set of tokens is identical, and attention is a weighted sum over a set." },
    { "text": "A different vector, because the order differs", "correct": false, "misconception": "attention-knows-order", "feedback": "Only if position information is added. Attention alone ignores order." },
    { "text": "Nothing, the final token cannot attend", "correct": false, "feedback": "It attends to itself and all earlier tokens." }
  ],
  "explanation": "This is why transformers add a position embedding to every token embedding."
}
```

```ptf-question
{
  "kind": "estimate_number",
  "id": "score-variance",
  "level": "expert",
  "purpose": "check",
  "objectives": ["query-key-value"],
  "question": "q and k each have 64 independent entries with mean 0 and variance 1. What is the variance of q · k before scaling?",
  "answer": 64,
  "tolerance": 4,
  "unit": "",
  "hints": ["Each product of two independent entries with variance 1 has variance 1.", "Variances of independent terms add up, and there are 64 terms."], "explanation": "A sum of 64 independent products, each with variance 1, has variance 64. Dividing by √64 = 8 brings it back to 1."
}
```

```ptf-question
{
  "kind": "free_text",
  "id": "self-vs-cross",
  "level": "expert",
  "purpose": "transfer",
  "objectives": ["query-key-value"],
  "question": "Explain the difference between self-attention, cross-attention and an encoder (unmasked) head, and give one use for each.",
  "rubric": ["Self-attention: Q, K, V from the same sequence", "Cross-attention: Q from one sequence, K and V from another", "Masking is independent of self/cross: decoder masks, encoder does not", "Uses: GPT decoder, translation decoder attending to encoder, classification/BERT encoder"],
  "sample_answer": "In self-attention, queries, keys and values all come from the same tokens (GPT). In cross-attention the queries come from one sequence and keys and values from another, e.g. a translation decoder reading the encoded source sentence. Whether a head is masked is a separate choice: decoder heads use the causal mask to allow generation, encoder heads let every token see every token, which suits classification.",
  "explanation": "Attention is a general mechanism; the source of K, V and the mask define its role."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "question-and-sign",
  "level": "child",
  "purpose": "check",
  "objectives": ["learned-attention"],
  "misconception": "attention-is-programmed",
  "question": "In \"The dog chased the ball because it was hungry\", the word \"it\" asks its little question. Who decided which word \"it\" listens to?",
  "options": [
    {
      "text": "The model learned it by reading lots and lots of text",
      "correct": true,
      "feedback": "Yes! Nobody tells it. From many sentences it learned that hungry things are usually animals, so \"it\" listens to \"dog\"."
    },
    {
      "text": "A programmer wrote a rule: \"it\" always means the dog",
      "correct": false, "misconception": "attention-is-programmed",
      "feedback": "No. There are far too many sentences for rules. The model learns it from examples."
    },
    {
      "text": "It always listens to the word right next to it",
      "correct": false, "misconception": "attention-is-nearest",
      "feedback": "No. The word next to it is \"because\", and that does not help. It listens to the word that fits its question."
    }
  ],
  "explanation": "Each word's question and each word's sign are learned from text, so the model finds the word that helps most, near or far."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "question-meets-sign",
  "level": "child",
  "purpose": "check",
  "objectives": [
    "query-key-value"
  ],
  "misconception": "attention-is-nearest",
  "question": "In attention, every word asks a little question and holds up a little sign saying what it is. When does a word take over a lot of another word's information?",
  "options": [
    {
      "text": "When its question fits the other word's sign well",
      "correct": true,
      "feedback": "Yes! A good match means: listen to that word. Then it takes over that word's information."
    },
    {
      "text": "When the other word is right next to it",
      "correct": false, "misconception": "attention-is-nearest",
      "feedback": "Not necessarily. A word far away can match much better."
    },
    {
      "text": "When the other word is the longest word in the sentence",
      "correct": false,
      "feedback": "No. Only how well the question and the sign fit decides."
    }
  ],
  "explanation": "Question = query, sign = key, the information passed on = value. The match between query and key decides how much of the value a word collects."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "far-away-subject",
  "level": "highschool",
  "purpose": "check",
  "objectives": [
    "learned-attention"
  ],
  "misconception": "attention-is-nearest",
  "question": "In \"The cat that the dogs chased all morning was tired\", the word \"was\" must find \"cat\", seven words back. How can attention do this?",
  "options": [
    {
      "text": "The weights come from how well learned queries and keys match, not from distance, so \"was\" can pick \"cat\" wherever it is",
      "correct": true,
      "feedback": "Right. The model learned from many sentences which kinds of words should match."
    },
    {
      "text": "It cannot: attention only looks at the nearest words",
      "correct": false, "misconception": "attention-is-nearest",
      "feedback": "No. Every earlier word is visible; distance is not built into the scores."
    },
    {
      "text": "A programmer wrote a grammar rule that links verbs to their subjects",
      "correct": false, "misconception": "attention-is-programmed",
      "feedback": "No. W_Q, W_K and W_V are learned from data like every other parameter."
    }
  ],
  "explanation": "Attention scores are q · k for every pair of visible tokens; training shapes the matrices so that useful pairs score high."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "matching-key-zero-value",
  "level": "college",
  "purpose": "check",
  "objectives": [
    "query-key-value"
  ],
  "misconception": "key-equals-value",
  "question": "A token's query matches key k2 very strongly (weight 0.95), but token 2's value vector is (0, 0). What does the token receive?",
  "options": [
    {
      "text": "Almost nothing from token 2: the key only decides the weight, what is passed on is the value",
      "correct": true,
      "feedback": "Right. The output is Σ weight · value, and token 2 contributes 0.95 · (0, 0)."
    },
    {
      "text": "Mostly k2, because it matched",
      "correct": false, "misconception": "key-equals-value",
      "feedback": "No. Keys are only used for matching; they are not passed on."
    },
    {
      "text": "Its own query back",
      "correct": false,
      "feedback": "No. The output is a weighted sum of the values of the visible tokens."
    }
  ],
  "explanation": "Query and key decide where to look; the value decides what is collected. Separate matrices let a token advertise one thing and pass on another."
}
```

```ptf-question
{
  "kind": "free_text",
  "id": "previous-token-head",
  "level": "expert",
  "purpose": "check",
  "objectives": [
    "learned-attention"
  ],
  "misconception": "attention-is-programmed",
  "question": "In a trained model one head attends almost only to the previous token. Was that programmed? Explain how such a pattern arises and what makes it possible.",
  "rubric": [
    "Not programmed: W_Q, W_K, W_V are learned by gradient descent on next-token loss",
    "The pattern helps prediction (e.g. bigram-like features, building block for induction heads)",
    "It needs position information: position embeddings let q · k depend on relative position",
    "Without positions attention works on a set and could not prefer the previous token"
  ],
  "sample_answer": "Nobody wrote it in. During training the query and key matrices are adjusted to lower the loss, and attending to the previous token is useful, for example as part of induction heads. It is only possible because position embeddings are added to x, so queries and keys carry position and q · k can be large exactly for position t − 1.",
  "explanation": "Attention patterns are learned features; their form is limited by what the inputs (token and position) make expressible."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "probe-too-big",
  "level": "highschool",
  "purpose": "probe",
  "objectives": [
    "query-key-value",
    "learned-attention"
  ],
  "question": "In \"The ball did not fit into the box because it was too big\", what decides which word \"it\" takes information from?",
  "options": [
    {
      "text": "A learned match between what \"it\" is looking for and what each earlier word offers",
      "correct": true,
      "feedback": "Right. The match is learned from many texts."
    },
    {
      "text": "Distance: the nearest noun wins",
      "correct": false,
      "misconception": "attention-is-nearest",
      "feedback": "The nearest noun is \"box\", but the ball is what is too big."
    },
    {
      "text": "A grammar rule written by the developers",
      "correct": false,
      "misconception": "attention-is-programmed",
      "feedback": "Nobody writes such rules; the model learns the matches from data."
    }
  ],
  "explanation": "Each token asks a question (query), earlier tokens say what they offer (key), and a good match means much of that token's information is collected."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "transfer-other-language",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": [
    "learned-attention"
  ],
  "question": "The same attention mechanism is trained once on English and once on Japanese, where the verb comes at the end of the sentence. Nobody changes the program. How can it work for both?",
  "options": [
    {
      "text": "The matches between queries and keys are learned from the texts of each language, so each model learns where to look",
      "correct": true,
      "feedback": "Right. The mechanism is the same; what matches what is learned."
    },
    {
      "text": "It cannot; the developers have to write new rules for Japanese",
      "correct": false,
      "misconception": "attention-is-programmed",
      "feedback": "There are no hand-written rules to replace."
    },
    {
      "text": "Attention always looks at the neighbouring words, and that works in any language",
      "correct": false,
      "misconception": "attention-is-nearest",
      "feedback": "Attention has no preference for neighbours; in Japanese the verb is often far away."
    }
  ],
  "explanation": "Attention does not contain knowledge about a language. Training on text fills in which words should listen to which."
}
```

# Further reading

Optional deep dive after the lesson; the element does not depend on it.

- [Let's build GPT: from scratch, in code, spelled out](https://www.youtube.com/watch?v=kCc8FmEb1nY&t=3720s): a single self-attention head built from queries, keys and values, with the notes on positions, batches, encoders and scaling (video, 1:02–1:20; college, expert).
- [Attention Is All You Need](https://arxiv.org/abs/1706.03762): the 2017 paper that introduced the transformer (paper; expert).

# Sources

Grounding: self-attention chapter of [^karpathy-gpt] and the original transformer paper [^vaswani].

[^karpathy-gpt]: Andrej Karpathy, "Let's build GPT: from scratch, in code, spelled out".
[^vaswani]: Vaswani et al., "Attention Is All You Need", 2017.
