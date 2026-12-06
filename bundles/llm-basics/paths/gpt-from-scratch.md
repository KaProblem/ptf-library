---
type: Learning Path
ptf_version: "0.1"
id: ptf:path/llm-basics/gpt-from-scratch
title: How GPT works, from scratch
description: Eleven steps (and one optional) from "predict the next character" to a small transformer that writes Shakespeare-like text, with runnable code for every step.
lang: en
goal: Understand how a GPT-style model is trained and how it generates text, well enough to explain it to someone else.
objectives:
  - Explain how a GPT turns text into numbers and predicts the next token.
  - Describe what training changes in the model and why, from a table of scores to a transformer.
  - Explain what is still missing between such a model and a chat assistant.
audience: [highschool, college]
steps:
  - element: ptf:el/llm-basics/tokenizer
  - { element: ptf:el/llm-basics/subword-tokens, optional: true }
  - element: ptf:el/llm-basics/training-examples
  - element: ptf:el/llm-basics/softmax
  - element: ptf:el/llm-basics/cross-entropy
  - element: ptf:el/llm-basics/bigram-model
  - element: ptf:el/llm-basics/causal-mask
  - element: ptf:el/llm-basics/self-attention
  - element: ptf:el/llm-basics/transformer-block
  - element: ptf:el/llm-basics/residual-stream
  - element: ptf:el/llm-basics/gpt-end-to-end
  - element: ptf:el/llm-basics/from-babbler-to-assistant
status: draft
version: 0.9.0
license: CC-BY-SA-4.0
generated: { by: claude/opus, at: 2026-10-26T12:30:00Z }
sources:
  - id: karpathy-gpt
    resource: https://www.youtube.com/watch?v=kCc8FmEb1nY
    title: "Andrej Karpathy: Let's build GPT: from scratch, in code, spelled out"
---

# Introduction

A language model does one thing over and over: given the text so far, estimate
what comes next, pick something, append it, repeat. The path builds this up
from the simplest possible model (it only looks at the last character) to a
transformer that looks at the whole context.

By the end the learner can explain, in their own words, one full prediction
and one training step of a GPT, and what is still missing to turn it into a
chat assistant. Each step takes about 10 to 20 minutes; the whole course fits
three sessions of about an hour.

# Steps

| # | Goal | Element | Simulator | Code step |
| --- | --- | --- | --- | --- |
| 1 | A language model predicts the next token; text becomes numbers | [Tokenizer](../elements/tokenizer.md) | guess-next-character, characters-to-numbers | tokenizer |
| 1b | Optional: how real models cut text into word pieces, and what that explains | [Subword tokens](../elements/subword-tokens.md) | merge-the-pair; explainer clip bpe-merges | |
| 2 | One chunk of text holds many examples; context length and batches | [Training examples](../elements/training-examples.md) | snippet-examples | batches |
| 3 | Scores become probabilities; sampling and temperature | [Softmax](../elements/softmax.md) | what-follows-h, pair-count-table, row-probabilities, dice-text, temperature-dial | bigram |
| 4 | Measuring how good a prediction is | [Cross-entropy loss](../elements/cross-entropy.md) | surprise-meter, text-loss, read-more-text | bigram |
| 5 | How a model learns: gradient steps, learning rate, the training loop, generation | [A first model that learns](../elements/bigram-model.md) | untrained-table, one-training-step, learning-rate-race, dice-text | bigram |
| 6 | Averaging over the past with a triangular mask | [Causal mask](../elements/causal-mask.md) | average-of-the-past, future-leak, weights-times-values, one-score-up, masked-softmax-table | averaging |
| 7 | Self-attention: query, key, value, masking, scaling by 1/√d | [Self-attention](../elements/self-attention.md) | who-does-she-mean, query-meets-key, value-message, word-order-blind, why-scale-scores | self-attention |
| 8 | Multi-head attention plus feed-forward make a block | [Transformer block](../elements/transformer-block.md) | three-attention-heads, each-word-alone, build-up-a-gpt | transformer-block |
| 9 | Making depth trainable: residual connections, layer norm, dropout; scaling up | [Residual stream](../elements/residual-stream.md) | signal-through-layers, layer-norm-tamer, dropout-switch, count-the-parameters | gpt |
| 10 | The whole machine: from text to the next token, what learns, the context window | [The whole machine](../elements/gpt-end-to-end.md) | follow-one-prediction, assemble-a-gpt, sliding-context-window, learned-or-fixed | gpt, generate |
| 11 | Decoder-only vs. encoder-decoder; pretraining vs. fine-tuning and RLHF | [From babbler to assistant](../elements/from-babbler-to-assistant.md) | who-only-continues-text, how-an-assistant-learns, how-much-bigger, who-may-listen | |

# Prior knowledge

- Learners who program or have trained a small neural network usually bring parts of steps 1 to 5: tokens, softmax, loss, gradient steps. Probe those steps with their `probe` questions and with "what does one training step change in the model?". Steps 6 to 9 (mask, attention, block, residual stream) are rarely known in detail, even by people who use language models every day.
- Regular users of chat assistants often know step 11 from the news, but mix up its stages. One question shows it quickly: what does a model that was only pretrained do with a question?
- Misconceptions worth one question each before skipping a step: "training stores the text" (step 5), "the model remembers the whole chat" (step 2), "attention looks at the neighbouring words" (step 7), "the model always takes the most likely token" (step 3).
- A learner who answers the probes of steps 1 to 4 securely can start at step 5, which then doubles as a review of them.

# Tutor notes

- Open the course with its introduction: what a GPT does, what the learner will be able to explain at the end, and the three-session plan. In later sessions, say where the learner is in the course before the next step.
- Simulators are aids: open one when its `use_when` fits the learner. Every simulator of this course is one idea on one screen, with a prediction first, and it looks the same at every level (SIMULATOR-SPEC.md §7 rules 3 and 4): you bring the depth, with plainer words or with the formula from the simulator's `note`. Say what to look for before, and talk about what the learner saw after.
- Every element has an optional `# Further reading` section with the matching part of the source video and papers. Offer it after the step, as a deep dive, never as a prerequisite.
- The guessing game of step 1 anchors everything that follows. Offer it to every learner; for one who already knows tokens it is a one-minute opener, not a lesson. In later sessions, recall it in one sentence instead of playing it again.
- Levels are depths, not parts (ptf-spec SPEC.md §5.2): stay at the learner's level for the whole course. Every element covers its objectives at every level, and so do the simulators listed for that level, so a learner never has to repeat a step at another level to get the whole idea. "Go deeper" means the same step again one level up (more terms, formulas and harder questions); offer it, never require it. Simulators listed only for higher levels are optional deepening.
- Typical pace at highschool level: steps 1 to 5 in one session of about an hour, steps 6 and 7 in a second session (self-attention is the core and deserves time), steps 8 to 11 in a third.
- Code (college and above, or whenever the learner wants to program): steps 1 to 10 list a step of the code lab `ptf:code/gpt-from-scratch` under `code`. Offer it after the simulator, never before. Copy the lab once (MCP `copy_code_lab`) and keep working in that copy, so the learner's changes carry over from step to step. Let the learner run the code themselves; suggest one of the step's `try` ideas, and compare their numbers with the reference losses below. The code for steps 1 to 6 runs within a minute on a laptop; steps 7 to 10 take a few minutes each, so start the run, then talk while it trains.
- Step 1b is optional: merging the most frequent pair by hand on a short text is the experience, on paper or in the simulator merge-the-pair. Offer it to learners who ask how real models cut text, who use language-model APIs (tokens are what they pay for), or who wonder why chat models miscount letters. The rest of the course stays at character level and does not depend on it.
- Step 3: say where logits come from before any question (numbers the model learned, not counts). The counting simulators (what-follows-h, pair-count-table, row-probabilities) show counted probabilities, which learners easily take for logits; say the difference when you use one.
- Tables by hand: pair-count-table, row-probabilities (step 3), weights-times-values and masked-softmax-table (step 6) have the course's tables in a size the learner can compute themselves (a 5 × 5 count table for a 14-character text, a 4 × 4 table of weights). Use one when a table stays abstract.
- Step 5 is where "learning" stops being magic: one-training-step before learning-rate-race helps most learners, after gradient and learning rate have been introduced (what they are, and what too small / too large do). Learners who already program can skip the highschool text and go straight to the code step.
- Step 6 is the bridge: make sure the learner has seen that masked softmax over all-zero scores reproduces the plain average, because self-attention only replaces those zeros with query · key.
- In step 7, let the learner guess who "she" refers to before showing any weights; most pick the nearest noun first, which is the hook for "attention is learned, not distance".
- Child level is available for tokenizer, self-attention and from-babbler-to-assistant; for a young learner, a short path tokenizer → self-attention → from-babbler-to-assistant works on its own.
- Step 10 is the review: let the learner order the parts without help first. Whatever they get wrong points to the step to revisit. At the end of the path the learner should be able to explain, in their own words, one full prediction and one training step; ask for both.
- Learners who struggle with step 4 usually need surprise-meter (one prediction) before text-loss (the average over a text).
- Reference numbers for later steps (from training a small model on about 1 million characters of Shakespeare, vocabulary 65): bigram loss about 2.5; one attention head 2.4; multi-head 2.28; with feed-forward 2.24; with residual blocks 2.08; with layer norm 2.06; scaled up (6 layers, 6 heads, 384 dimensions, about 10 million parameters) 1.48. GPT-3 for comparison: 175 billion parameters, trained on 300 billion tokens.
