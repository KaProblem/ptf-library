---
type: Learning Element
ptf_version: "0.1"
id: ptf:el/llm-basics/gpt-end-to-end
title: The whole machine
description: All parts of a GPT in one picture, from text to the next token, what training changes, and how generation repeats the whole pipeline once per token inside a fixed context window.
lang: en
levels: [highschool, college, expert]
objectives:
  - id: trace-prediction
    text: Trace one prediction through all parts of a GPT, from text to the next token.
    criteria:
      highschool: "Puts the parts in order from text to the next token and says in a sentence what each does."
      college: "Traces the tensor shapes through the pipeline and tells training (all positions) from generation (last position)."
      expert: "Accounts for the parameters per block and for where the compute per generated token goes."
  - id: learned-vs-fixed
    text: Say which parts are learned in training and which are fixed, and what the context window limits.
    criteria:
      highschool: "Sorts the parts into learned and fixed and says what happens to text outside the context window."
      college: "Lists the groups of learned parameters and explains why the input is cropped to block_size."
      expert: "Explains what limits the context window, in the architecture and in cost."
terms:
  introduces: [forward pass]
  requires: [token, context window, tokenizer, transformer block, logit, softmax, sampling, temperature, causal mask, loss]
tags: [llm, gpt, transformer, generation, context-window, parameters, summary]
about:
  - wikidata: Q116777014
    label: generative pre-trained transformer
  - wikidata: Q125619872
    label: context window
requires:
  - ptf:el/llm-basics/residual-stream
leads_to:
  - ptf:el/llm-basics/from-babbler-to-assistant
duration_min: { highschool: 20, college: 25, expert: 15 }
simulators:
  - ref: ptf:sim/follow-one-prediction@^1.0.0
    station: follow-one-prediction
    levels: [highschool, college, expert]
    role: explore
    note: "College and above, shapes for one sequence of T = 11 characters with C = 32 and a vocabulary of 65: ids (T), embeddings (T, C), after the blocks (T, C), logits (T, 65) of which only the last row is used, probabilities (65). In training every shape gets a leading batch dimension B."
    use_when: "the learner should follow one familiar prompt through all stages of the model"
  - ref: ptf:sim/assemble-a-gpt@^1.0.0
    station: assemble-a-gpt
    levels: [highschool, college, expert]
    role: practice
    note: "Works well after follow-one-prediction, as a recall of the order."
    use_when: "the learner should put the parts of a GPT in order themselves"
  - ref: ptf:sim/sliding-context-window@^1.0.0
    station: sliding-context-window
    levels: [highschool, college, expert]
    role: explore
    note: "College and above: the limit comes from the position embedding table, which has one row per position; in code `idx[:, -block_size:]`."
    use_when: "the learner asks why a model forgets the beginning of a long text, or thinks it remembers the whole conversation"
  - ref: ptf:sim/learned-or-fixed@^1.0.0
    station: learned-or-fixed
    levels: [highschool, college, expert]
    role: practice
    note: "Layer norm is left out on purpose: its normalising is a rule, but it has a learned scale and shift. Mention it at college level and above."
    use_when: "the learner should sort which parts training changes and which are fixed rules"
code:
  - ref: ptf:code/gpt-from-scratch@^1.0.0
    step: gpt
    levels: [college, expert]
    note: Train the laptop preset and keep out/gpt.pt.
  - ref: ptf:code/gpt-from-scratch@^1.0.0
    step: generate
    levels: [college, expert]
    note: Use --explain to watch the probabilities for each new character.
sources:
  - id: karpathy-gpt
    resource: https://www.youtube.com/watch?v=kCc8FmEb1nY
    title: "Andrej Karpathy: Let's build GPT: from scratch, in code, spelled out"
generated: { by: claude/opus, at: 2026-10-26T14:30:00Z }
status: draft
version: 0.6.0
license: CC-BY-SA-4.0
---

# Introduction

- All the pieces are in place; this step puts them into one picture.
- It is the moment to check that the whole pipeline makes sense.
- Afterwards the learner can explain how a GPT produces text, end to end.

# Core

A GPT is one pipeline that runs once per new token: the tokenizer turns
text into ids; token and position embeddings turn ids into vectors; a stack
of transformer blocks lets every position gather what it needs from earlier
positions and process it; a final layer turns the last position's vector
into a score for every token; softmax makes probabilities; one token is
sampled and appended. Training changes only the numbers inside the
embeddings, blocks and final layer, using the loss on the real next token.
The model never sees more than its context window.

# Key facts

- Pipeline and shapes for a batch of B sequences of T tokens, width C, vocabulary V: ids (B, T) → embeddings (B, T, C) → N blocks, shape unchanged (B, T, C) → final layer norm and linear layer → logits (B, T, V) → for generation only the last position (B, V) → softmax → sample (B, 1).
- Inside one block (pre-norm): x = x + MultiHeadAttention(LayerNorm(x)); x = x + FeedForward(LayerNorm(x)). Attention weights per head have shape (B, T, T); each head outputs (B, T, C / heads); the heads are concatenated back to C.
- Learned parameters: token embedding table, position embedding table, query/key/value and projection matrices, feed-forward layers, layer norm scale and shift, final linear layer. Fixed rules: tokenizer, causal mask, softmax, sampling (temperature and top-k are settings, not learned).
- Training predicts all T next tokens of every sequence in parallel (the mask makes that honest); generation produces one token per full forward pass.
- Context window (block_size): the input is cropped to the last block_size tokens because there are only that many position embeddings. Anything earlier has no influence on the next token.
- The small Shakespeare model: 6 blocks, 6 heads, C = 384, context 256, dropout 0.2, about 10.8 million parameters, validation loss about 1.48. A laptop-sized version (4 blocks, C = 128, context 64, 0.8 million parameters) trains on a 4-core CPU in about 7 minutes and reaches about 1.68.
- Temperature divides the logits before softmax: below 1 sharpens the distribution (safer, more repetitive), above 1 flattens it (more varied, more mistakes). Top-k samples only among the k most likely tokens.

# Level: highschool

<!-- ptf:text v2 -->

Start by putting the parts in order without help: tokenizer, embeddings,
blocks, output layer, softmax, sampling. If you get stuck, ask yourself what
each part needs as input.

Here is the journey of one prediction. The model has read "to be or no".
First every character becomes a number. Each number is swapped for a list
of numbers, a vector, that says what the character is and where it stands.
Then the blocks do their work: in each one, every position looks back at
the earlier ones and takes what it needs, then thinks about it on its own.
After all blocks, the vector at the last position, the "o", knows a lot
about "to be or n". A last layer turns it into a score for every possible
character, softmax turns the scores into probabilities, and "t" comes out
on top. A weighted die picks one. It is appended, and everything starts
again from the beginning for the next character.

Two things to keep. First, the model writes one character per full run,
never a whole sentence at once. Second, it only sees a fixed number of
recent characters. What falls out of that window is gone.

And what did training change? Only the numbers in the tables and layers.
The rules, like the mask or the die, stay the same forever.

# Level: college

<!-- ptf:text v2 -->

Name each shape before reading on, for a batch of B = 4 sequences of
T = 8 characters, width C = 32 and V = 65: the ids, the embeddings, the
output of a block, the logits.

One prediction, end to end: the tokenizer maps text to ids (B, T); token
embeddings plus position embeddings give x (B, T, C); a stack of blocks
(multi-head attention under a causal mask, then a per-position feed-forward
network, each with layer norm and a residual connection) keeps the shape
(B, T, C) while every position gathers what it needs from earlier ones; a
final layer norm and the linear head give logits (B, T, V); softmax turns the
last position's logits into probabilities; one token is sampled, appended,
and the whole pass runs again. B and T never change inside the model; only
the last dimension does, from ids to C, to C / heads inside each head, back
to C, and finally to V.

In code, `GPT.forward` is embeddings, `self.blocks(x)`, `self.ln_f`,
`self.lm_head`, loss on all positions; `generate` crops to `block_size`, keeps
`logits[:, -1, :]`, divides by temperature, applies softmax,
`torch.multinomial`, `torch.cat`. Training changes only the parameters:
embeddings, attention and feed-forward weights, layer-norm scales and the
head. The tokenizer, the mask, softmax and sampling are fixed. Anything older
than `block_size` tokens is cropped away. Training computes T predictions
per sequence in one pass; generation throws away all but the last one,
which is why it is slower per token. (Real systems cache keys and values of
earlier positions; that is an optimisation, not a change to the model.)

# Level: expert

<!-- ptf:text v2 -->

Budget first: how many weights does one block of width 384 hold, and how
many do six blocks hold? (About 12 · 384² ≈ 1.77 M per block, 10.6 M for six,
against a printed total of 10.8 M with embeddings and head.)

A GPT is an autoregressive pipeline run once per generated token: tokenize;
embed tokens and positions; apply L pre-norm blocks, each x + MHA(LN(x)) with
a causal mask, then x + MLP(LN(x)), with 4 · C² weights in attention and
8 · C² in the MLP; final LN; project to V logits; softmax with temperature;
sample; append; crop to the context window. Training learns embeddings,
block weights, norms and the head by minimising next-token cross-entropy on
all positions in parallel; the tokenizer, the mask and the sampling rule are
fixed, and nothing outside the window can influence a prediction.

Compute per generated token is dominated by the blocks (about 2 FLOPs per
parameter), and attention adds a term linear in the context length per token
(quadratic over a whole sequence); KV caching avoids recomputing earlier
positions. The architecture by itself has no memory beyond the window, no
notion of truth beyond the training distribution and no goal other than
continuing the document; tokenisation at scale, fine-tuning and
reinforcement learning from human feedback address those gaps in the next
element.

# Misconceptions

- **generates-all-at-once**: The model writes a whole answer in one go → it predicts one token per forward pass and repeats.
- **model-remembers-everything**: The model remembers the whole conversation → it only sees the last block_size tokens; anything earlier has no effect.
- **mask-is-learned**: The causal mask is learned during training → it is a fixed rule; only the attention scores inside it are learned.
- **softmax-before-blocks**: Probabilities are computed early and then refined → softmax comes once, at the very end, after the final linear layer.
- **attention-weights-shape**: Attention weights have one number per position and channel → they have one number per pair of positions, (T, T) per head.

# Questions

```ptf-question
{
  "kind": "multiple_choice",
  "id": "passes",
  "level": "highschool",
  "purpose": "check",
  "objectives": ["trace-prediction"],
  "misconception": "generates-all-at-once",
  "question": "To write 100 characters, how often does the model run through all its blocks?",
  "options": [
    { "text": "100 times, once per character", "correct": true, "feedback": "Right. One next token per pass." },
    { "text": "Once; it writes all 100 at the same time", "correct": false, "misconception": "generates-all-at-once", "feedback": "No. It never plans the whole text in one go." },
    { "text": "As often as it has blocks", "correct": false, "feedback": "No. The number of passes depends on the length of the output." }
  ],
  "explanation": "Generation is a loop around the whole pipeline: predict, append, repeat."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "window",
  "level": "highschool",
  "purpose": "check",
  "objectives": ["learned-vs-fixed"],
  "misconception": "model-remembers-everything",
  "question": "A model with a context of 8 characters has written 'to be or not to be'. Which characters does it use to predict the next one?",
  "options": [
    { "text": "Only the last 8: 'ot to be'", "correct": true, "feedback": "Right. Everything before the window is invisible." },
    { "text": "All 18 characters", "correct": false, "misconception": "model-remembers-everything", "feedback": "No. Only the last 8 go in." },
    { "text": "A summary of the beginning plus the last 8", "correct": false, "misconception": "model-remembers-everything", "feedback": "No. Nothing is summarised; the rest is simply cut off." }
  ],
  "explanation": "The input is cropped to the last block_size tokens."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "learned-parts",
  "level": "highschool",
  "purpose": "check",
  "objectives": ["learned-vs-fixed"],
  "misconception": "mask-is-learned",
  "question": "Which of these does training change?",
  "options": [
    { "text": "The embedding tables and the weights in the blocks", "correct": true, "feedback": "Right. Those are the parameters." },
    { "text": "The causal mask", "correct": false, "misconception": "mask-is-learned", "feedback": "No. The mask is a fixed rule." },
    { "text": "The softmax formula", "correct": false, "feedback": "No. Softmax is fixed; it has no parameters." }
  ],
  "explanation": "Training adjusts parameters: embeddings, attention and feed-forward weights, layer norm scale and shift, the final linear layer."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "logits-shape",
  "level": "college",
  "purpose": "check",
  "objectives": ["trace-prediction"],
  "question": "Batch B = 4, context T = 8, width C = 32, vocabulary V = 65. What is the shape of the logits that the model returns in training?",
  "options": [
    { "text": "(4, 8, 65)", "correct": true, "feedback": "Right. One score per vocabulary entry, at every position of every sequence." },
    { "text": "(4, 65)", "correct": false, "feedback": "That is what generation keeps (last position only); training uses all positions." },
    { "text": "(4, 8, 32)", "correct": false, "feedback": "That is the shape before the final linear layer." }
  ],
  "explanation": "Training predicts the next token at every position; generation keeps only logits[:, -1, :]."
}
```

```ptf-question
{
  "kind": "cloze",
  "id": "pipeline-cloze",
  "level": "college",
  "purpose": "check",
  "objectives": ["trace-prediction"],
  "misconception": "softmax-before-blocks",
  "text": "ids → token + position {{1}} → transformer {{2}} → final linear layer → {{3}} → sample.",
  "gaps": [
    { "answer": "embeddings", "accepted": ["embedding"] },
    { "answer": "blocks", "accepted": ["block"] },
    { "answer": "softmax" }
  ],
  "hints": ["The ids are turned into vectors by looking them up in two tables.", "The stack repeats one unit of attention plus feed-forward; scores become probabilities only at the very end."], "explanation": "Softmax comes once, at the very end."
}
```

```ptf-question
{
  "kind": "estimate_number",
  "id": "block-params",
  "level": "expert",
  "purpose": "transfer",
  "question": "About how many weights (in millions) does one transformer block with width C = 384 hold, using 12 · C²?",
  "answer": 1.77,
  "tolerance": 0.2,
  "hints": ["384² = 147,456.", "Multiply by 12 and write the result in millions."], "explanation": "12 · 384² ≈ 1.77 million: 4 · C² in attention (query, key, value, projection) and 8 · C² in the feed-forward layer with inner width 4C."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "fixed-or-learned",
  "level": "expert",
  "purpose": "check",
  "objectives": ["learned-vs-fixed"],
  "misconception": "model-remembers-everything",
  "question": "A user pastes 10,000 tokens into a model with a 4,096-token window and asks about the first paragraph. Which statement is correct?",
  "options": [
    {
      "text": "After cropping, the first paragraph never reaches the model; no learned weight can recover it",
      "correct": true,
      "feedback": "Right. The window is a hard limit of the forward pass; parameters only hold what training put there."
    },
    {
      "text": "The KV cache keeps the cropped tokens available to attention",
      "correct": false, "misconception": "model-remembers-everything",
      "feedback": "No. The cache only stores keys and values of tokens inside the window, to avoid recomputing them."
    },
    {
      "text": "The residual stream carries a summary of the cropped tokens forward",
      "correct": false, "misconception": "model-remembers-everything",
      "feedback": "No. The residual stream lives at the positions inside the current window; cropped positions have no stream at all."
    }
  ],
  "explanation": "Context length is fixed by the architecture (and position encoding) and by cost; memory beyond it needs a system around the model, such as retrieval."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "longer-context",
  "level": "college",
  "purpose": "check",
  "objectives": [
    "learned-vs-fixed"
  ],
  "misconception": "model-remembers-everything",
  "question": "A model was trained with block_size 256. You feed it 512 tokens. What happens?",
  "options": [
    {
      "text": "The input is cropped to the last 256 tokens, because there are only 256 learned position embeddings; the earlier tokens have no influence",
      "correct": true,
      "feedback": "Right. The context window is fixed by the position table learned in training."
    },
    {
      "text": "It reads all 512 tokens, attention works on any length",
      "correct": false, "misconception": "model-remembers-everything",
      "feedback": "Attention would, but the position embedding table has only 256 rows, so the implementation crops the input."
    },
    {
      "text": "It learns the new positions while you use it",
      "correct": false,
      "feedback": "No. Parameters do not change during use."
    }
  ],
  "explanation": "The position embeddings are learned parameters of a fixed size; the cropping rule is fixed code."
}
```

```ptf-question
{
  "kind": "free_text",
  "id": "trace-shapes",
  "level": "expert",
  "purpose": "check",
  "objectives": [
    "trace-prediction"
  ],
  "misconception": "softmax-before-blocks",
  "question": "Follow the generation of one token through a GPT with batch 1, context T = 256, width C = 384, 6 blocks and vocabulary V = 65: give the shape after each stage and say where the next token is chosen.",
  "rubric": [
    "ids (1, 256) → token + position embeddings (1, 256, 384)",
    "Each of the 6 blocks keeps (1, 256, 384)",
    "Final layer norm and linear layer give logits (1, 256, 65)",
    "Only the last position (1, 65) is used; softmax then sampling gives (1, 1), appended to the input"
  ],
  "sample_answer": "ids (1, 256) → embeddings (1, 256, 384) → 6 blocks, shape unchanged → final layer norm and linear layer → logits (1, 256, 65) → take position 256: (1, 65) → softmax → sample one token (1, 1) → append and crop to 256 for the next pass.",
  "explanation": "Softmax comes once, at the very end; each new token needs a full forward pass."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "probe-200-tokens",
  "level": "highschool",
  "purpose": "probe",
  "objectives": [
    "trace-prediction"
  ],
  "question": "A chat model writes an answer of 200 tokens. How does the answer come about?",
  "options": [
    {
      "text": "Token by token: each new token needs a full run through the model, with the text so far as input",
      "correct": true,
      "feedback": "Right: 200 tokens, 200 runs."
    },
    {
      "text": "In one run that outputs all 200 tokens",
      "correct": false,
      "misconception": "generates-all-at-once",
      "feedback": "One run gives one new token."
    },
    {
      "text": "It first computes probabilities for the whole answer and then improves them block by block",
      "correct": false,
      "misconception": "softmax-before-blocks",
      "feedback": "Probabilities come once, at the very end of a run, and only for the next token."
    }
  ],
  "explanation": "A GPT predicts one token, appends it and starts again with the longer text."
}
```

```ptf-question
{
  "kind": "free_text",
  "id": "transfer-hello-story",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": [
    "trace-prediction"
  ],
  "question": "Your friend types \"Hello\" into a small GPT, and one more character appears. Tell the story of that one character: which stations did the text pass through, in order?",
  "rubric": [
    "The tokenizer turns the text into numbers",
    "The numbers become vectors (token and position)",
    "The blocks let each position collect information from earlier ones and process it",
    "The final layer gives a score for every token, softmax turns the scores into probabilities",
    "One token is drawn, turned back into a character and appended"
  ],
  "sample_answer": "The tokenizer turns \"Hello\" into numbers. Each number is looked up as a vector, and its position is added. The blocks let every position collect what it needs from earlier positions and work on it. At the last position a final layer gives a score for every possible token, softmax makes probabilities, one token is drawn, and the tokenizer turns it back into a character.",
  "explanation": "Text → numbers → vectors → blocks → scores → probabilities → one new token."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "transfer-temperature-change",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": [
    "learned-vs-fixed"
  ],
  "question": "After training, an engineer lowers the temperature from 1.0 to 0.7, and the answers become more predictable. Did the model have to be trained again?",
  "options": [
    {
      "text": "No: the temperature belongs to the fixed rule for drawing the next token; the learned numbers stay as they are",
      "correct": true,
      "feedback": "Right. It is applied to the scores after the model has computed them."
    },
    {
      "text": "Yes: the temperature is one of the numbers the model learns",
      "correct": false,
      "feedback": "Training never changes the temperature; people set it when the model is used."
    },
    {
      "text": "No, but the causal mask had to be learned again",
      "correct": false,
      "misconception": "mask-is-learned",
      "feedback": "The mask is a fixed rule too; it is never learned."
    }
  ],
  "explanation": "Learned: embeddings, blocks, final layer. Fixed: tokenizer, mask, softmax and the way the next token is drawn, including the temperature."
}
```

# Examples

The generation loop of the finished model:

```python
@torch.no_grad()
def generate(model, idx, max_new_tokens, temperature=1.0):
    for _ in range(max_new_tokens):
        idx_cond = idx[:, -block_size:]           # crop to the context window
        logits = model(idx_cond)[:, -1, :]        # (B, V): only the last position
        probs = F.softmax(logits / temperature, dim=-1)
        idx_next = torch.multinomial(probs, num_samples=1)
        idx = torch.cat((idx, idx_next), dim=1)   # append and run again
    return idx
```

# Further reading

Optional deep dive after the lesson; the element does not depend on it.

- [Let's build GPT: from scratch, in code, spelled out](https://www.youtube.com/watch?v=kCc8FmEb1nY&t=5220s): scaling up the model, the final code and a walk through nanoGPT (video, 1:27–1:42; college).
- [nanoGPT](https://github.com/karpathy/nanoGPT): a compact GPT implementation that can train GPT-2-sized models (code; expert).

# Sources

Grounding: final model and generation chapters of [^karpathy-gpt].

[^karpathy-gpt]: Andrej Karpathy, "Let's build GPT: from scratch, in code, spelled out".
