---
type: Learning Element
ptf_version: "0.1"
id: ptf:el/llm-basics/from-babbler-to-assistant
title: From babbler to assistant
description: A pretrained decoder-only transformer only continues documents; fine-tuning on example dialogues and reinforcement learning from human feedback turn it into an assistant, at a scale thousands of times larger than a toy model.
lang: en
levels: [child, highschool, college, expert]
objectives:
  - id: document-completer
    text: Explain why a pretrained model continues documents instead of answering questions.
    criteria:
      child: "Says, with an example, that a model that has only read texts goes on with the text instead of helping."
      highschool: "Predicts what a model that was only pretrained does with a question, and says why."
      college: "Explains the behaviour from the training objective and the data, not from model size or architecture."
      expert: "Explains why a prompt that looks like a page of solved questions gets answers out of a base model, and what that implies."
  - id: training-stages
    text: Describe the training stages that turn it into an assistant, and how large real models are.
    criteria:
      child: "Says that people show the model good answers and tell it which answers they like better."
      highschool: "Names the stages in order (pretraining, example conversations, feedback on answers) and the gap in size to a toy model."
      college: "Describes pretraining, supervised fine-tuning, the reward model and reinforcement learning, with their relative data sizes."
      expert: "Explains the role of the reward model and of the KL term, and names an alternative to the classic pipeline."
terms:
  introduces: [pretraining, fine-tuning, document completer, decoder-only]
  requires: [token, transformer block, causal mask]
tags: [llm, pretraining, fine-tuning, rlhf, decoder-only, encoder-decoder, scale]
about:
  - wikidata: Q117286419
    label: fine-tuning
  - wikidata: Q115570683
    label: reinforcement learning from human feedback
  - wikidata: Q115305900
    label: large language model
requires:
  - ptf:el/llm-basics/gpt-end-to-end
duration_min: { child: 10, highschool: 15, college: 20, expert: 15 }
simulators:
  - ref: ptf:sim/who-only-continues-text@^1.0.0
    station: who-only-continues-text
    levels: [child, highschool, college, expert]
    role: explore
    note: "All texts are re-created examples, not model output."
    use_when: "the learner should see a model that was only pretrained miss the point of a question"
  - ref: ptf:sim/how-an-assistant-learns@^1.0.0
    station: how-an-assistant-learns
    levels: [child, highschool, college, expert]
    role: practice
    note: "College and above: the stages are pretraining, supervised fine-tuning, reward modelling and reinforcement learning (RLHF)."
    use_when: "the learner wants to know how a text completer becomes an assistant"
  - ref: ptf:sim/how-much-bigger@^1.0.0
    station: how-much-bigger
    levels: [child, highschool, college, expert]
    role: explore
    note: "Numbers: about 10 million parameters and 1 million characters for the course model; GPT-3 has 175 billion parameters and read about 300 billion tokens."
    use_when: "the learner asks how big real models are"
  - ref: ptf:sim/who-may-listen@^1.0.0
    station: who-may-listen
    levels: [highschool, college, expert]
    role: explore
    note: "Expert: the original encoder-decoder transformer uses all three patterns; GPT keeps only the decoder blocks and drops cross-attention."
    use_when: "the learner asks about other kinds of transformers, such as encoders or translation models"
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

- The model built so far writes text that looks like what it read, but it is no assistant.
- This step shows what is added to get from there to a chat assistant.
- Afterwards the learner can name the stages of training and compare a toy model with a real one.

# Core

Everything up to here builds a model that continues text in the style of
what it read. Trained on the internet, it completes documents; it does not
answer questions. An assistant needs further training: first on example
conversations, then with feedback on which answers people prefer. The
architecture stays the same decoder-only transformer, only much bigger.

# Key facts

- GPT is decoder-only: causal self-attention blocks, no encoder, no cross-attention. That is all it needs for generating text.
- The original transformer (2017) was an encoder-decoder for translation: the encoder reads the source sentence with unmasked attention; the decoder generates the target with causal self-attention plus cross-attention to the encoder.
- Stage 1, pretraining: next-token prediction on a huge text corpus. Result: a document completer. Asked a question, it may continue with more questions, as a forum page would.
- Stage 2, supervised fine-tuning: training on question–answer examples written by people, a much smaller dataset (thousands of examples rather than billions of tokens). The model learns the format "question, then helpful answer".
- Stage 3, reward model: people rank several model answers; a second model learns to predict these rankings.
- Stage 4, reinforcement learning (e.g. PPO) against the reward model; stages 3 and 4 are known together as RLHF.
- Scale: a small Shakespeare model has about 10 million parameters and saw about 1 million characters; GPT-3 has 175 billion parameters (about 17,500 times more) and was trained on about 300 billion tokens.
- The pretraining stage is by far the most expensive: thousands of GPUs over weeks for models of GPT-3 size.

# Level: child

<!-- ptf:text v1 -->

Imagine a parrot that has listened to the radio for years. Say "How do you
bake a cake?" and it might answer "How do you bake bread? How do you bake
cookies?", because it has heard lots of lists of questions. It sounds like
language, but it is not helping you.

A language model that has only read texts is a bit like that parrot. It is
very good at continuing text. To make it a helpful assistant, people show it
many good examples: a question, and then a helpful answer. After that, people
look at its answers and say which ones they like better, and it practises
until it gets better at what people find helpful.

And it is big. If a small model were a single sheet of paper, a model like
GPT-3 would be a stack of 17,500 sheets: taller than a grown-up.

# Level: highschool

<!-- ptf:text v1 -->

Guess first: you give a model that has only been trained to continue
internet text the start "How do I bake an apple pie?". What does it write?
Often not a recipe, but more questions, like a forum page: "How long does
yeast dough need to rise? Can you freeze apples?". It is a document
completer: it continues the text the way such texts usually go on.

To turn it into an assistant, three more steps follow. First, it is trained
further on example conversations written by people, so it learns the
pattern "question, then helpful answer". Second, people compare several of
its answers and rank them; a second model learns to predict these rankings.
Third, the assistant practises against that judge and is rewarded for
answers the judge rates highly. This is called reinforcement learning from
human feedback (RLHF).

The building plan does not change: it is the same stack of attention and
feed-forward blocks with residual connections. What changes is the size. A
small model that writes fake Shakespeare has about 10 million adjustable
numbers; GPT-3 has 175 billion.

# Level: college

<!-- ptf:text v2 -->

Predict first: a base model trained only on web text gets the prompt "What
is the capital of France?". Which continuation is most likely, an answer or
a list of more quiz questions? Often the list: it continues documents.

The decoder-only transformer models p(x_t | x_<t) and is trained by maximum
likelihood on a large corpus, so its behaviour mirrors the distribution of
documents rather than the intent of a user. Assistant behaviour comes from a
post-training pipeline on the same architecture: supervised fine-tuning
(SFT) on curated prompt–response pairs; a reward model r(prompt, response)
trained on human preference comparisons; then policy optimisation (PPO)
maximising r with a KL penalty towards the SFT model to avoid reward hacking
(RLHF). Scale is the other ingredient: a 10-million-parameter toy model
against 175 billion parameters and about 300 billion training tokens for
GPT-3, roughly 17,500 times as many parameters.

Encoder-decoder models remain useful where input and output are distinct
sequences (translation, summarisation) and encoder-only models where no
generation is needed (classification, retrieval embeddings).

# Level: expert

<!-- ptf:text v2 -->

Before reading: a base model already answers well if the prompt looks like
a Q&A page with three solved examples. What does that say about where an
assistant's capabilities come from?

A pretrained decoder maximises the likelihood of web documents, so it
completes documents; assistant behaviour is post-trained into the same
architecture at much larger scale (10⁸ to 10¹² parameters, 10¹¹ to 10¹³
tokens). The classic pipeline is SFT on demonstrations, a reward model from
pairwise human preferences (Bradley–Terry), and PPO maximising
r − β · KL(π ‖ π_SFT); the KL term keeps the policy near the distribution
the reward model was trained on, without it the policy exploits reward-model
errors (reward hacking) and degrades its language.

Post-training has diversified: direct preference optimisation (DPO) and
related methods optimise preferences without an explicit reward model or RL
loop; constitutional and AI-feedback methods replace part of the human
labels; reinforcement learning with verifiable rewards trains reasoning on
maths and code with automatic checking. Scaling follows predictable power
laws in parameters, data and compute; compute-optimal training (Chinchilla)
shifted the field from very large undertrained models to smaller ones on
more tokens. Most capability comes from pretraining; post-training mainly
elicits and shapes it, which is why base models can already do much with
careful few-shot prompting.

# Misconceptions

- **pretraining-makes-assistant**: Pretraining on internet text yields a helpful assistant → it yields a document completer; assistant behaviour comes from fine-tuning and RLHF.
- **decoder-needed-everywhere**: Every transformer task needs the causal mask → only generation needs it; understanding tasks can use unmasked encoders.
- **chatgpt-different-architecture**: Assistants use a fundamentally different architecture from a small GPT → the core is the same decoder-only transformer, scaled up and post-trained.
- **scale-is-small**: Big models are maybe a hundred times bigger than toy models → GPT-3 has about 17,500 times the parameters of a 10-million-parameter model.

# Questions

```ptf-question
{
  "kind": "multiple_choice",
  "id": "parrot",
  "level": "child",
  "purpose": "warmup",
  "misconception": "pretraining-makes-assistant",
  "question": "A model has only read lots of texts. You type \"How do you bake a cake?\". What might it do?",
  "options": [
    { "text": "Write more questions, like a list it has seen before", "correct": true, "feedback": "Yes! It continues the text the way texts often continue." },
    { "text": "Always give you a recipe", "correct": false, "misconception": "pretraining-makes-assistant", "feedback": "Not necessarily. It has not yet learned that it should help; it only continues text." },
    { "text": "Ask you to bake together", "correct": false, "feedback": "That would be cute, but it just continues text the way it has seen it." }
  ],
  "explanation": "Being helpful is learned later, from good examples and feedback."
}
```

```ptf-question
{
  "kind": "ordering",
  "id": "training-stages",
  "level": "highschool",
  "purpose": "check",
  "objectives": ["training-stages"],
  "misconception": "pretraining-makes-assistant",
  "instruction": "Put the training stages of an assistant in order.",
  "items": ["Pretraining on huge amounts of text (next-token prediction)", "Fine-tuning on example conversations", "Training a reward model from human rankings", "Reinforcement learning against the reward model"],
  "explanation": "Language first, then the dialogue format, then a judge of quality, then practice against the judge."
}
```

```ptf-question
{
  "kind": "estimate_number",
  "id": "scale-factor",
  "level": "highschool",
  "purpose": "warmup",
  "misconception": "scale-is-small",
  "question": "A small model has 10 million parameters, GPT-3 has 175 billion. How many times bigger is GPT-3?",
  "answer": 17500,
  "tolerance": 2500,
  "unit": "times",
  "hints": ["Write both numbers in millions: 10 and 175,000.", "175,000 ÷ 10."], "explanation": "175,000,000,000 / 10,000,000 = 17,500."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "which-architecture",
  "level": "college",
  "purpose": "transfer",
  "misconception": "decoder-needed-everywhere",
  "question": "Which architecture fits each task best? Sentiment classification of a review / translating German to English / a chat assistant.",
  "options": [
    { "text": "Encoder / encoder-decoder / decoder-only", "correct": true, "feedback": "Right. No generation, distinct input and output sequences, open-ended generation." },
    { "text": "Decoder-only / encoder / encoder-decoder", "correct": false, "feedback": "No. An encoder alone cannot generate a translation, and a chat model is typically decoder-only." },
    { "text": "Decoder-only for all three, nothing else works", "correct": false, "misconception": "decoder-needed-everywhere", "feedback": "Decoder-only models can do all three, but the claim that nothing else works is wrong: encoders are standard for classification." }
  ],
  "explanation": "The mask and the source of keys and values define the architecture's role."
}
```

```ptf-question
{
  "kind": "free_text",
  "id": "kl-penalty",
  "level": "expert",
  "purpose": "check",
  "objectives": ["training-stages"],
  "question": "In RLHF, why is the policy usually penalised for diverging from the supervised fine-tuned model (KL penalty)?",
  "rubric": ["The reward model is an imperfect proxy", "Unconstrained optimisation exploits its errors (reward hacking)", "The KL term keeps outputs close to the distribution the reward model was trained on", "It preserves language quality and diversity"],
  "sample_answer": "The reward model only approximates human preferences and is reliable near the outputs it was trained on. Without a constraint the policy finds outputs that score highly but are bad (reward hacking) and its language degrades. The KL penalty keeps it close to the SFT model, where the reward model's judgments are trustworthy.",
  "explanation": "Optimising a learned proxy needs a leash; the KL penalty is that leash."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "parrot-to-helper",
  "level": "child",
  "purpose": "check",
  "objectives": ["training-stages"],
  "misconception": "pretraining-makes-assistant",
  "question": "The model has read lots and lots of texts. What do people do next so that it helps you instead of just continuing your text?",
  "options": [
    {
      "text": "Show it many good examples of questions with helpful answers, and tell it which of its answers they like better",
      "correct": true,
      "feedback": "Yes! First good examples, then practice with people saying which answer is better."
    },
    {
      "text": "Nothing, reading more texts is enough",
      "correct": false, "misconception": "pretraining-makes-assistant",
      "feedback": "Reading more makes it a better parrot, but not a helper. It needs examples of helping."
    },
    {
      "text": "Build a completely new computer brain",
      "correct": false, "misconception": "chatgpt-different-architecture",
      "feedback": "No. It keeps the same brain; it only practises in a new way."
    }
  ],
  "explanation": "A model that only read texts continues them. Example answers and people's feedback teach it to help."
}
```

```ptf-question
{
  "kind": "ordering",
  "id": "post-training-order",
  "level": "college",
  "purpose": "check",
  "objectives": ["training-stages"],
  "misconception": "pretraining-makes-assistant",
  "instruction": "Put the stages of building a chat assistant in order.",
  "items": [
    "Pretraining on a large text corpus (next-token prediction)",
    "Supervised fine-tuning on prompt–response pairs",
    "Training a reward model on human preference comparisons",
    "Policy optimisation against the reward model with a KL penalty"
  ],
  "explanation": "Pretraining gives a document completer; SFT teaches the answer format; the reward model and RL with a KL penalty shape which answers it prefers."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "quiz-continues",
  "level": "child",
  "purpose": "check",
  "objectives": [
    "document-completer"
  ],
  "misconception": "pretraining-makes-assistant",
  "question": "A model has only read lots of texts from the internet. You type \"What is the capital of France?\" and it writes \"What is the capital of Spain? What is the capital of Italy?\". Why?",
  "options": [
    {
      "text": "It learned to continue texts, and on many pages one quiz question is followed by more questions",
      "correct": true,
      "feedback": "Yes! It does what it practised: guess how the text goes on."
    },
    {
      "text": "It does not know the answer",
      "correct": false, "misconception": "pretraining-makes-assistant",
      "feedback": "It may well 'know' Paris; it just was never taught to answer instead of continuing."
    },
    {
      "text": "It is making fun of you",
      "correct": false,
      "feedback": "No. It has no intention; it continues the text the way texts usually go on."
    }
  ],
  "explanation": "A model that only read texts is a text continuer. Answering helpfully has to be taught afterwards."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "base-model-output",
  "level": "highschool",
  "purpose": "check",
  "objectives": [
    "document-completer"
  ],
  "misconception": "pretraining-makes-assistant",
  "question": "Which output is typical for a model that was only pretrained, when you give it \"How do I bake bread?\"",
  "options": [
    {
      "text": "\"How do I bake a cake? How do I make pizza dough? Posted in Baking Questions\"",
      "correct": true,
      "feedback": "Right. It continues the document, as a forum page would go on."
    },
    {
      "text": "A friendly step-by-step recipe with a short introduction",
      "correct": false, "misconception": "pretraining-makes-assistant",
      "feedback": "That is the behaviour fine-tuning adds; pretraining alone does not aim for it."
    },
    {
      "text": "\"I am a language model and cannot bake.\"",
      "correct": false, "misconception": "pretraining-makes-assistant",
      "feedback": "Such answers are also learned in post-training; a base model has no idea it is an assistant."
    }
  ],
  "explanation": "Pretraining teaches 'predict the next token of internet text'. The result is a document completer."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "why-completer",
  "level": "college",
  "purpose": "check",
  "objectives": [
    "document-completer"
  ],
  "question": "Why does next-token prediction on internet text produce a document completer rather than an assistant?",
  "options": [
    {
      "text": "The objective rewards the most likely continuation of real documents, and documents rarely consist of a question followed by a careful answer to that very user",
      "correct": true,
      "feedback": "Right. The model imitates its training distribution; helpful answers have to be made likely by fine-tuning."
    },
    {
      "text": "Because pretraining uses a causal mask",
      "correct": false,
      "feedback": "The mask is needed for generation in both stages; it does not decide the behaviour."
    },
    {
      "text": "Because the model is too small",
      "correct": false,
      "feedback": "Even GPT-3 with 175 billion parameters is a document completer after pretraining."
    }
  ],
  "explanation": "Behaviour follows the data and the objective. Supervised fine-tuning on question–answer pairs and RLHF shift the distribution towards helpful answers."
}
```

```ptf-question
{
  "kind": "free_text",
  "id": "prompt-base-model",
  "level": "expert",
  "purpose": "check",
  "objectives": [
    "document-completer"
  ],
  "question": "You only have a pretrained base model. How can you still get useful answers to questions, and why does that work? What does fine-tuning add beyond that?",
  "rubric": [
    "Frame the input as the start of a document whose natural continuation is the answer",
    "For example a few question–answer pairs (few-shot) or a FAQ format",
    "Works because the model continues documents in their style",
    "Fine-tuning and RLHF make answering the default, follow instructions without framing and shape style and refusals"
  ],
  "sample_answer": "Write a prompt that looks like a document where the answer comes next, e.g. a FAQ with three solved question–answer pairs and then my question with 'A:'. The base model continues the pattern because that is the likely continuation. Fine-tuning makes this the default behaviour without framing, and RLHF further shapes which answers are preferred.",
  "explanation": "A base model's capabilities are there after pretraining; post-training changes which behaviour is the most likely one."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "probe-decline-meeting",
  "level": "highschool",
  "purpose": "probe",
  "objectives": [
    "document-completer"
  ],
  "question": "A model was trained on a huge amount of web text and on nothing else. A user types: \"Write me a polite email declining a meeting.\" What is a likely output?",
  "options": [
    {
      "text": "Text that continues the request, for example more requests of this kind or a forum page, and not necessarily the email",
      "correct": true,
      "feedback": "Right. It goes on with the document; it was never taught to carry out a request."
    },
    {
      "text": "A polite email, because it has read millions of emails",
      "correct": false,
      "misconception": "pretraining-makes-assistant",
      "feedback": "It can write emails, but it has not learned that a request should be answered."
    },
    {
      "text": "An error message, because only chat models are built in a way that can produce text",
      "correct": false,
      "misconception": "chatgpt-different-architecture",
      "feedback": "The way it is built is the same; what differs is the further training."
    }
  ],
  "explanation": "A model that was only pretrained completes documents. Answering requests is taught in later training stages."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "transfer-recipe-page",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": [
    "document-completer"
  ],
  "question": "You only have a pretrained model without any assistant training, and you want a pancake recipe. Which input is most likely to get you one?",
  "options": [
    {
      "text": "The beginning of a recipe page: \"Grandma's pancakes. Ingredients:\"",
      "correct": true,
      "feedback": "Right. The most likely continuation of that page is the recipe."
    },
    {
      "text": "The question \"Can you give me a pancake recipe?\"",
      "correct": false,
      "misconception": "pretraining-makes-assistant",
      "feedback": "It may continue with more questions or a forum reply; nothing makes it answer."
    },
    {
      "text": "The command \"RECIPE MODE ON\"",
      "correct": false,
      "misconception": "pretraining-makes-assistant",
      "feedback": "It knows no commands; it continues whatever text it gets."
    }
  ],
  "explanation": "With a document completer you get what you want by starting the document that would contain it."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "transfer-how-much-data",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": [
    "training-stages"
  ],
  "question": "After pretraining on billions of tokens comes the stage with example conversations written by people. How much data does it need, and what does it teach?",
  "options": [
    {
      "text": "Far less, thousands of examples: it teaches the form \"question, then helpful answer\"",
      "correct": true,
      "feedback": "Right. The knowledge is there already; this stage teaches the behaviour."
    },
    {
      "text": "About as much again: helpfulness has to be learned from scratch",
      "correct": false,
      "feedback": "No. It builds on what pretraining learned and needs only a small fraction of the data."
    },
    {
      "text": "None: reading still more web text makes the model helpful by itself",
      "correct": false,
      "misconception": "pretraining-makes-assistant",
      "feedback": "More of the same text gives a better completer, not an assistant."
    }
  ],
  "explanation": "Pretraining is by far the largest and most expensive stage. The later stages are small by comparison and change how the model behaves."
}
```

# Further reading

Optional deep dive after the lesson; the element does not depend on it.

- [Let's build GPT: from scratch, in code, spelled out](https://www.youtube.com/watch?v=kCc8FmEb1nY&t=6120s): decoder-only vs. encoder-decoder, nanoGPT, and how ChatGPT is trained from pretraining to RLHF (video, 1:42–1:56; highschool, college).
- [Training language models to follow instructions with human feedback](https://arxiv.org/abs/2203.02155): the InstructGPT paper behind the fine-tuning and RLHF stages (paper; expert).

# Sources

Grounding: decoder-only vs. encoder-decoder and ChatGPT training chapters of [^karpathy-gpt].

[^karpathy-gpt]: Andrej Karpathy, "Let's build GPT: from scratch, in code, spelled out".
