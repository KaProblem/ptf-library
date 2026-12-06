---
type: Bundle
okf_version: "0.2"
ptf_version: "0.1"
id: llm-basics
title: How large language models work
description: From "guess the next character" to the transformer, built up step by step with hands-on simulators.
lang: en
license: CC-BY-SA-4.0
version: 0.12.0
tags: [llm, machine-learning, gpt]
generated: { by: claude/opus, at: 2026-10-26T12:30:00Z }
---

# Contents

This bundle explains how a GPT-style language model works, without assuming any
prior knowledge. It started as a pilot for the Personal Tutor Format and now
covers the whole path from next-character prediction to an assistant like
ChatGPT, in eleven steps with a simulator for each, plus an optional step on
subword tokens. Learners who want
to build it themselves get the code lab `gpt-from-scratch`: one runnable
Python file per step, from the tokenizer to a trained GPT that writes text.

## Paths

- [How GPT works, from scratch](paths/gpt-from-scratch.md)

## Elements

| Element | Levels | Simulator |
| --- | --- | --- |
| [Tokenizer](elements/tokenizer.md) | child, highschool, college | guess-next-character, characters-to-numbers |
| [Subword tokens](elements/subword-tokens.md) | highschool, college | none (explainer clip) |
| [Training examples, context and batches](elements/training-examples.md) | highschool, college, expert | snippet-examples |
| [Softmax](elements/softmax.md) | highschool, college, expert | what-follows-h, pair-count-table, row-probabilities, dice-text, temperature-dial |
| [Cross-entropy loss](elements/cross-entropy.md) | highschool, college, expert | surprise-meter, text-loss, read-more-text |
| [A first model that learns](elements/bigram-model.md) | highschool, college, expert | untrained-table, one-training-step, learning-rate-race, dice-text |
| [Looking back: the causal mask](elements/causal-mask.md) | highschool, college, expert | average-of-the-past, future-leak, weights-times-values, one-score-up, masked-softmax-table |
| [Self-attention](elements/self-attention.md) | child, highschool, college, expert | who-does-she-mean, query-meets-key, value-message, word-order-blind, why-scale-scores |
| [The transformer block](elements/transformer-block.md) | highschool, college, expert | three-attention-heads, each-word-alone, build-up-a-gpt |
| [Making depth trainable](elements/residual-stream.md) | highschool, college, expert | signal-through-layers, layer-norm-tamer, dropout-switch, count-the-parameters |
| [The whole machine](elements/gpt-end-to-end.md) | highschool, college, expert | follow-one-prediction, assemble-a-gpt, sliding-context-window, learned-or-fixed |
| [From babbler to assistant](elements/from-babbler-to-assistant.md) | child, highschool, college, expert | who-only-continues-text, how-an-assistant-learns, how-much-bigger, who-may-listen |

## Code

| Code lab | Steps | Needs |
| --- | --- | --- |
| [gpt-from-scratch](../../code/gpt-from-scratch/1.0.0/README.md) | tokenizer, batches, bigram, averaging, self-attention, transformer-block, gpt, generate | Python 3.10+, PyTorch; runs on a laptop CPU |
