---
type: Learning Element
ptf_version: "0.1"
id: ptf:el/llm-basics/training-examples
title: Training examples, context and batches
description: One chunk of text holds many training examples at once; the context length limits how far back the model can look, and batches process independent chunks in parallel.
lang: en
levels: [highschool, college, expert]
objectives:
  - id: many-examples
    text: Explain how one chunk of text contains many training examples at once.
    criteria:
      highschool: "Lists the examples contained in a short chunk and counts them."
      college: "Writes x and y for a chunk and reads off the context and target of one position."
      expert: "Counts the supervised targets of a batch and explains why they do not leak into each other."
  - id: context-and-batches
    text: Describe what the context length limits and why batches do not influence each other.
    criteria:
      highschool: "Says what the model cannot see beyond its context length and that chunks in a batch do not influence each other."
      college: "Gives the shape of a batch, why batching exists and what cropping does at generation time."
      expert: "Explains what makes the context length a hard limit and a limit of cost."
terms:
  introduces: [training example, context length, context window, batch]
  requires: [token]
tags: [llm, training, context-window, block-size, batch]
about:
  - wikidata: Q125619872
    label: context window
  - wikidata: Q7617819
    label: stochastic gradient descent
requires:
  - ptf:el/llm-basics/tokenizer
leads_to:
  - ptf:el/llm-basics/softmax
duration_min: { highschool: 10, college: 15, expert: 10 }
figures:
  - id: chunk-examples
    objectives: [many-examples]
    use_when: after the learner has guessed how many examples a chunk holds, to show them one by one
simulators:
  - ref: ptf:sim/snippet-examples@^1.0.0
    station: snippet-examples
    levels: [highschool, college, expert]
    role: explore
    note: "College and above: in code x is the snippet without its last character and y the snippet shifted by one."
    use_when: "the learner should see that one snippet of text holds one example per position"
code:
  - ref: ptf:code/gpt-from-scratch@^1.0.0
    step: batches
    levels: [college, expert]
    note: Change --block-size and count the examples per chunk.
sources:
  - id: karpathy-gpt
    resource: https://www.youtube.com/watch?v=kCc8FmEb1nY
    title: "Andrej Karpathy: Let's build GPT: from scratch, in code, spelled out"
generated: { by: claude/opus, at: 2026-10-26T13:30:00Z }
status: draft
version: 0.7.0
license: CC-BY-SA-4.0
---

# Introduction

- A model learns from pairs of "text so far" and "next token".
- This step shows how a single piece of text yields many such pairs, and why there is a limit on how far back the model looks.
- Afterwards the learner can count the examples in a chunk and explain the context window.

# Core

A model learns from pairs "text so far → next token". A chunk of T + 1
tokens contains T such pairs at once: after the first token, after the first
two, and so on up to T tokens of context. T is the context length (block
size), also called the context window: the model never looks further back
than that. Many chunks are
processed side by side in a batch, but they never influence each other.

# Key facts

- The text is split into a training part (about 90 %) and a held-out validation part (about 10 %).
- A chunk of block_size + 1 tokens gives block_size examples: inputs x = tokens 0…T−1, targets y = tokens 1…T. Example t has context x[0..t] and target y[t].
- Training on all context lengths from 1 to T means the model can later start generating from a single token.
- At generation time the context is cropped to the last T tokens; anything earlier is invisible to the model.
- A batch has shape (B, T): B random chunks of T tokens. Batching exists for speed on GPUs; the chunks are completely independent.
- Example sizes: block_size 8 and batch 4 for a toy model; block_size 256 and batch 64 for a small Shakespeare model; GPT-3 used a context of 2048 tokens.

# Level: highschool

<!-- ptf:text v1 -->

Take the word "hello" and play the game "guess what comes next". After "h"
the answer is "e". After "he" it is "l". After "hel" it is "l" again, after
"hell" it is "o". One word of five letters gave you four practice questions,
each with a longer piece of context.

A language model is trained exactly like this, just with huge amounts of
text. It cuts the text into chunks of a fixed length, for example 8
characters, and turns each chunk into 8 practice questions. This fixed
length is its context window: when the model writes, it only ever looks at
the last 8 (or 256, or 2,048) tokens, never further back.

To be fast, the computer works on many chunks at the same time, a batch.
Think of a class where 64 pupils each solve their own worksheet: they work
at the same time, but nobody copies from anybody else.

# Level: college

<!-- ptf:text v2 -->

How many supervised predictions are in the 9-token chunk "First Cit"?
Count before reading on: the answer is 8, one for every prefix
("F" → "i", "Fi" → "r", …, "First Ci" → "t").

In general a chunk of block_size + 1 tokens gives block_size examples:
inputs x = tokens 0…T−1, targets y = x shifted by one, and example t has
context x[0..t] and target y[t]. Sample B random offsets into the token
stream and stack the chunks into x and y of shape (B × T). The model
outputs logits of shape (B, T, V), and the loss is the mean cross-entropy
over all B·T positions, so one forward pass trains every context length
1…T at once. That is why the model can later start generating from a
single token; the causal mask (later in this path) keeps position t from
seeing tokens after t.

T is also a hard limit: at generation time the context is cropped to the
last T tokens, and nothing earlier reaches the model. The B rows of a batch
never interact; batching exists only to keep the GPU busy, and the loss is
just averaged over them. A held-out validation split (about 10 %) is
evaluated the same way, averaged over several batches to reduce noise.

# Level: expert

<!-- ptf:text v2 -->

B = 64 chunks of text, each with block_size T = 256, are processed together;
such a group is called a batch. Predict the number of supervised targets in
it (answer: 64 · 256 = 16,384), and why none of them leaks information into
another.

Next-token training turns every chunk of T + 1 tokens into T examples with
contexts of length 1…T, trained in one pass with x and y = x shifted by
one; the causal mask restricts position t to tokens ≤ t, and the batch
dimension is fully independent, so the loss is a mean over B·T conditionally
independent predictions. At inference the context is cropped to the last T
tokens.

Context length is a hard architectural limit for learned absolute position
embeddings (positions beyond block_size have no embedding) and a cost limit
for attention, which is O(T²) in time and memory per layer. Longer contexts
use relative or rotary position encodings, sparse or linear attention
variants, and KV caching at inference. Random-offset sampling means epochs
are only approximate; production pipelines pack several documents into one
row with separator tokens and then mask attention across document boundaries,
because otherwise packed documents would interact.

# Misconceptions

- **one-example-per-chunk**: A chunk of text is one training example → a chunk of T + 1 tokens contains T examples, one for each prefix length.
- **unlimited-memory**: The model remembers everything said earlier in a long conversation → it only sees the last block_size tokens; everything before is gone unless it is repeated.
- **batch-elements-interact**: Chunks in the same batch learn from each other → they are processed in parallel but completely independently.

# Questions

```ptf-question
{
  "kind": "estimate_number",
  "id": "examples-per-chunk",
  "level": "highschool",
  "purpose": "warmup",
  "misconception": "one-example-per-chunk",
  "question": "A chunk of 9 characters is taken from the training text. How many 'guess the next character' examples does it contain?",
  "answer": 8,
  "tolerance": 0,
  "unit": "examples",
  "hints": ["After the 1st character you guess the 2nd, after the first two the 3rd, and so on.", "The last character has nothing after it to guess."], "explanation": "Context of 1, 2, … 8 characters, each with the following character as the target: 8 examples."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "long-chat",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": ["context-and-batches"],
  "misconception": "unlimited-memory",
  "question": "A model has a context window of 256 characters. In a long chat you mentioned your name 2,000 characters ago. What happens when it writes its next reply?",
  "options": [
    { "text": "It cannot see your name any more", "correct": true, "feedback": "Right. Only the last 256 characters go into the model." },
    { "text": "It remembers, because it learned your name", "correct": false, "misconception": "unlimited-memory", "feedback": "No. The model does not learn while you chat; it only sees what is in the window." },
    { "text": "It sees a summary of everything earlier", "correct": false, "misconception": "unlimited-memory", "feedback": "Not by itself. Some apps add summaries, but the model only sees what is put into the window." }
  ],
  "explanation": "The context window is a hard limit: tokens outside it do not exist for the model."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "batch-independence",
  "level": "college",
  "purpose": "check",
  "objectives": ["context-and-batches"],
  "misconception": "batch-elements-interact",
  "question": "A batch has shape (4, 8). How many independent sequences are processed, and can a token in sequence 1 attend to sequence 3?",
  "options": [
    { "text": "4 sequences; no", "correct": true, "feedback": "Right: 4 sequences of 8 tokens, each a separate pool." },
    { "text": "32 tokens in one sequence; yes", "correct": false, "misconception": "batch-elements-interact", "feedback": "No. The batch dimension only stacks independent examples." },
    { "text": "8 sequences; only within the same column", "correct": false, "misconception": "batch-elements-interact", "feedback": "No. Shape (B, T) = (4, 8) means 4 sequences of length 8." }
  ],
  "explanation": "Batched matrix multiplications run the same computation for each of the B sequences separately."
}
```

```ptf-question
{
  "kind": "cloze",
  "id": "x-and-y",
  "level": "college",
  "purpose": "check",
  "objectives": ["many-examples"],
  "text": "For a chunk [18, 47, 56, 57, 58], the inputs are x = [18, 47, 56, 57] and the targets are y = {{1}}. The example at position 2 has context {{2}} and target {{3}}.",
  "gaps": [
    { "answer": "[47, 56, 57, 58]", "accepted": ["47, 56, 57, 58"] },
    { "answer": "[18, 47, 56]", "accepted": ["18, 47, 56"] },
    { "answer": "57" }
  ],
  "hints": ["y is x shifted by one position.", "Position 2 (counting from 0) has seen x[0] to x[2] and must predict y[2]."], "explanation": "y is x shifted by one. Position t (counting from 0) sees x[0..t] and must predict y[t]."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "worksheets",
  "level": "highschool",
  "purpose": "check",
  "objectives": ["context-and-batches"],
  "misconception": "batch-elements-interact",
  "question": "A model trains on a batch of 4 chunks at the same time. One chunk is from Hamlet, one from a cookbook. What does the cookbook chunk learn from the Hamlet chunk?",
  "options": [
    {
      "text": "Nothing; the chunks are worked on side by side but separately",
      "correct": true,
      "feedback": "Right. Like pupils with their own worksheets: same time, no copying."
    },
    {
      "text": "It borrows words from Hamlet as extra context",
      "correct": false, "misconception": "batch-elements-interact",
      "feedback": "No. Each chunk is its own context; the batch only makes the computer faster."
    },
    {
      "text": "It averages its predictions with Hamlet's",
      "correct": false, "misconception": "batch-elements-interact",
      "feedback": "No. Only the losses are averaged at the end; the predictions stay separate."
    }
  ],
  "explanation": "A batch is for speed. Every chunk is predicted from its own text only."
}
```

```ptf-question
{
  "kind": "free_text",
  "id": "packing",
  "level": "expert",
  "purpose": "check",
  "objectives": ["context-and-batches"],
  "misconception": "batch-elements-interact",
  "question": "A pipeline packs three short documents into one row of 2,048 tokens. What goes wrong if it trains as usual, and how is it fixed?",
  "rubric": [
    "Within a row, later tokens can attend to tokens of earlier, unrelated documents",
    "The model learns spurious dependencies across document boundaries",
    "Fix: separator tokens plus an attention mask that blocks attention across boundaries (or reset positions per document)",
    "Rows of a batch remain independent either way"
  ],
  "sample_answer": "The causal mask only blocks the future, so tokens of document 3 can attend to documents 1 and 2 and learn fake dependencies. Add separator tokens and a block-diagonal causal mask (and reset positions) so each document only sees itself.",
  "explanation": "Rows in a batch never interact, but positions within a row do, so packing needs its own mask."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "hello-examples",
  "level": "highschool",
  "purpose": "check",
  "objectives": [
    "many-examples"
  ],
  "misconception": "one-example-per-chunk",
  "question": "The chunk \"hello\" (5 characters) is used for training. Which guessing examples does it contain?",
  "options": [
    {
      "text": "h → e, he → l, hel → l, hell → o: four examples",
      "correct": true,
      "feedback": "Right. Every prefix is a context, and the character after it is the target."
    },
    {
      "text": "Only one: hell → o",
      "correct": false, "misconception": "one-example-per-chunk",
      "feedback": "That is one of them, but every shorter prefix gives an example too."
    },
    {
      "text": "Five, one for each character",
      "correct": false,
      "feedback": "The last character has nothing after it, so 5 characters give 4 examples."
    }
  ],
  "explanation": "A chunk of T + 1 tokens gives T examples, one for each context length from 1 to T."
}
```

```ptf-question
{
  "kind": "estimate_number",
  "id": "predictions-per-step",
  "level": "expert",
  "purpose": "check",
  "objectives": [
    "many-examples"
  ],
  "misconception": "one-example-per-chunk",
  "question": "A batch has shape (64, 256): 64 chunks of 256 tokens. How many next-token examples does it contain?",
  "answer": 16384,
  "tolerance": 0,
  "hints": ["Each row of 256 tokens gives one example per position.", "64 · 256."], "explanation": "Each of the 64 rows gives 256 examples (contexts of length 1 to 256): 64 · 256 = 16,384 examples, all trained at the same time."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "probe-short-start",
  "level": "highschool",
  "purpose": "probe",
  "objectives": [
    "many-examples"
  ],
  "question": "A model is always trained on chunks of 9 tokens. Why can it later continue a text that is only 3 tokens long?",
  "options": [
    {
      "text": "Every chunk also held examples with 1, 2, 3 … tokens of text before the token to guess, so short starts were practised too",
      "correct": true,
      "feedback": "Right. One chunk is many examples of growing length."
    },
    {
      "text": "It cannot; it needs exactly the length it was trained on",
      "correct": false,
      "misconception": "one-example-per-chunk",
      "feedback": "A chunk is not one example of fixed length; it contains an example for every length."
    },
    {
      "text": "It fills in the missing tokens from texts it remembers",
      "correct": false,
      "feedback": "Nothing is filled in. The model predicts from whatever text it is given."
    }
  ],
  "explanation": "A chunk of 9 tokens gives 8 examples: guess the 2nd token from the 1st, the 3rd from the first two, and so on."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "transfer-row-row",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": [
    "many-examples"
  ],
  "question": "A chunk consists of the four words \"row row row your\", and each word is one token. Which examples does it contain?",
  "options": [
    {
      "text": "row → row; row row → row; row row row → your",
      "correct": true,
      "feedback": "Right: three examples, one for every length of the text so far."
    },
    {
      "text": "Only one: row row row → your",
      "correct": false,
      "misconception": "one-example-per-chunk",
      "feedback": "That is the longest example; the two shorter ones are in the chunk as well."
    },
    {
      "text": "Four, one for each word",
      "correct": false,
      "feedback": "The last word has nothing after it to guess, so there are three."
    }
  ],
  "explanation": "A chunk of 4 tokens holds 3 examples. It does not matter whether a token is a character or a word."
}
```

# Further reading

Optional deep dive after the lesson; the element does not depend on it.

- [Let's build GPT: from scratch, in code, spelled out](https://www.youtube.com/watch?v=kCc8FmEb1nY&t=780s): splitting train and validation data, block size and batches, shown in code (video, 0:13–0:22; college).
- [nanoGPT](https://github.com/karpathy/nanoGPT): a compact GPT implementation whose data loader works exactly like this (code; college, expert).

# Sources

Grounding: data loading and batching chapter of [^karpathy-gpt].

[^karpathy-gpt]: Andrej Karpathy, "Let's build GPT: from scratch, in code, spelled out".
