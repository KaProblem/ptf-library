---
type: Learning Element
ptf_version: "0.1"
id: ptf:el/llm-basics/tokenizer
title: Tokenizer
description: A language model never sees letters or words, only numbers; the tokenizer turns text into those numbers and back.
lang: en
levels: [child, highschool, college]
objectives:
  - id: numbers-not-letters
    text: Explain why a language model works with numbers instead of letters or words.
    criteria:
      child: "Says that the program can only calculate with numbers, so every letter gets one."
      highschool: "Explains that the model receives and returns token IDs and that the IDs are labels without meaning."
      college: "Explains IDs as arbitrary indices into a table whose meaning has to be learned."
  - id: encode-decode
    text: Turn a short text into tokens and numbers and back, and say what the vocabulary is.
    criteria:
      child: "Turns a short word into numbers with a given code, and back."
      highschool: "Encodes and decodes a short text with a given vocabulary and says what the vocabulary is."
      college: "Describes encode and decode as inverse functions and the trade-off between vocabulary size and sequence length."
terms:
  introduces: [token, tokenizer, vocabulary]
tags: [llm, tokenizer, vocabulary]
about:
  - wikidata: Q2438971
    label: tokenization
  - wikidata: Q2143407
    label: lexical token
leads_to:
  - ptf:el/llm-basics/subword-tokens
  - ptf:el/llm-basics/training-examples
  - ptf:el/llm-basics/softmax
duration_min: { child: 5, highschool: 10, college: 15 }
simulators:
  - ref: ptf:sim/guess-next-character@^1.0.0
    station: guess-next-character
    levels: [child, highschool, college]
    role: explore
    note: "Five rounds. Ask afterwards what they used to guess (spelling, grammar, meaning); the model starts with far less."
    use_when: "at the very start, so the learner feels the task of a language model before any term is named"
  - ref: ptf:sim/characters-to-numbers@^1.0.0
    station: characters-to-numbers
    levels: [child, highschool, college]
    role: explore
    note: "College and above: this is `stoi`/`encode` in the code lab; real models use word pieces instead of characters, the principle is the same."
    use_when: "the learner should see text turn into numbers and what happens to a character outside the vocabulary"
code:
  - ref: ptf:code/gpt-from-scratch@^1.0.0
    step: tokenizer
    levels: [college, expert]
    note: Run it on the learner's own text and compare vocabulary sizes.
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

- A language model has one job: guess what comes next in a text.
- Before it can do that, text has to become numbers; this step shows how.
- Afterwards the learner can explain what a token is and why the choice of tokens matters.

# Core

A language model predicts what comes next in a text. It cannot work with
letters directly, so a tokenizer cuts the text into pieces (tokens) and gives
every possible piece a number. The model only ever sees and produces these
numbers.

# Key facts

- The set of all tokens is the **vocabulary**; its size is written V.
- Character-level tokenizer: every distinct character is a token. A text of about 1 million characters of Shakespeare has V = 65 (letters, digits, punctuation, space, newline).
- Real models use subword tokenizers such as byte-pair encoding (BPE). GPT-2's vocabulary has 50,257 tokens; a common English word is often one token, a rare word several.
- Trade-off: a small vocabulary means long sequences of tokens; a large vocabulary means short sequences but more to learn per token.
- Encoding (text → numbers) and decoding (numbers → text) must be exact inverses.
- The numbers are arbitrary labels. Token 46 is not "more" than token 45.

# Level: child

<!-- ptf:text v2 -->

Let's play a game. I write the start of a sentence and stop: "Once upon a ti…".
What letter comes next? You knew it, because you have heard many stories.

A computer program can learn the same game, but it cannot read letters like
you do. It can only work with numbers. So first we give every letter a
number, like a secret code: a = 1, b = 2, and so on, and even the space gets
a number. All the letters that have a number together are the program's
alphabet; grown-ups call it the **vocabulary**. Now "ab" becomes 1, 2, and
the program learns which number usually comes next. When it answers with a
number, we look it up in the code and turn it back into a letter.

The numbers are only names, like the numbers on football shirts: number 2 is
not "more of a letter" than number 1.

# Level: highschool

<!-- ptf:text v2 -->

Before any explanation, try being the model yourself: look at a piece of text
that stops in the middle of a word and guess the next character. You will be
right surprisingly often, because you know spelling, grammar and meaning.

A language model plays exactly this game, but a computer can only calculate
with numbers, so it never sees letters. A **tokenizer** makes the
translation. The simplest tokenizer gives every character that occurs in the
training text its own number: for a large Shakespeare text that is 65
different characters, so the numbers run from 0 to 64. "Hi!" might become
[20, 47, 2]. These 65 characters are the model's whole **vocabulary**. The
model answers with a number too, and the tokenizer translates it back:
2 → "!". Encoding and decoding must fit together exactly.

The numbers are just labels. That "a" is 39 and "b" is 40 tells the model
nothing; everything it knows about letters it has to learn from text.

Big models like ChatGPT cut text into larger pieces, often whole words or
parts of words. That makes texts shorter in tokens, but the model needs to
know about 50,000 or more different pieces.

# Level: college

<!-- ptf:text v2 -->

Guess the next character of "To be or not to b". A language model solves
this task billions of times, but as a neural network it can only compute
with numbers, so text has to be mapped to integers first.

A tokenizer is a pair of functions encode: string → list of ints and
decode: list of ints → string with decode(encode(s)) = s. A character-level
tokenizer builds a lookup table from the sorted set of characters in the
corpus (`stoi`, `itos`); for about 1 million characters of Shakespeare the
vocabulary has V = 65 entries. The IDs are arbitrary indices: sorting the
characters is a convenience, and any similarity between tokens has to be
learned later in the embedding vectors.

Subword tokenizers such as BPE start from bytes and repeatedly merge the
most frequent adjacent pair into a new token until the vocabulary reaches a
target size (50,257 for GPT-2). The choice is a trade-off: a small V gives
long sequences, a large V short sequences but more parameters, since the
model's input and output layers have one row per token (V × d each), and
sequence length in tokens limits how much text fits into the context window.

# Misconceptions

- **model-sees-words**: The model reads words like we do → it only receives token IDs, numbers without built-in meaning.
- **tokens-are-words**: A token is always a word → tokens can be single characters, word pieces, whole words or even several words, depending on the tokenizer.
- **ids-carry-meaning**: Token 46 is close in meaning to token 45 → IDs are arbitrary labels; any meaning has to be learned later (in embeddings).

# Questions

```ptf-question
{
  "kind": "guess_next",
  "id": "guess-1",
  "level": "child",
  "purpose": "warmup",
  "intro": "Be the language model: which letter comes next?",
  "prefix": "Once upon a ti",
  "answer": "m",
  "hint": "Fairy tales often start like this.",
  "explanation": "\"Once upon a time\": you knew it from many stories. A language model learns such patterns from lots of text."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "what-model-sees",
  "level": "highschool",
  "purpose": "check",
  "objectives": ["numbers-not-letters"],
  "misconception": "model-sees-words",
  "question": "What does a language model actually receive as input?",
  "options": [
    { "text": "A list of numbers, one per token", "correct": true, "feedback": "Right. The tokenizer turns text into numbers before the model sees it." },
    { "text": "The words, like a person reading", "correct": false, "misconception": "model-sees-words", "feedback": "No. The model has no access to letters or words, only to token IDs." },
    { "text": "A picture of the text", "correct": false, "feedback": "No. Text models get token IDs, not images." }
  ],
  "explanation": "Text → tokenizer → token IDs → model. The model's answer is also a token ID, which the tokenizer turns back into text."
}
```

```ptf-question
{
  "kind": "estimate_number",
  "id": "vocab-size",
  "level": "highschool",
  "purpose": "check",
  "objectives": ["encode-decode"],
  "question": "A character-level tokenizer reads 1 million characters of Shakespeare. About how many different tokens will its vocabulary have?",
  "answer": 65,
  "tolerance": 20,
  "unit": "tokens",
  "hints": ["Count the kinds of characters, not the characters: capital and small letters, punctuation, space, newline.", "52 letters plus about a dozen other signs."], "explanation": "65: upper- and lowercase letters (52), punctuation, digits that occur, space and newline. Even a huge text uses only a small set of characters."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "id-meaning",
  "level": "college",
  "purpose": "check",
  "objectives": ["numbers-not-letters"],
  "misconception": "ids-carry-meaning",
  "question": "In a character-level vocabulary, 'a' has ID 39 and 'b' has ID 40. What can the model conclude from this?",
  "options": [
    { "text": "Nothing; the IDs are arbitrary labels", "correct": true, "feedback": "Right. Similarity has to be learned, e.g. in embedding vectors." },
    { "text": "'a' and 'b' are similar because their IDs are close", "correct": false, "misconception": "ids-carry-meaning", "feedback": "No. Sorting the characters is a convenience, not information." },
    { "text": "'b' is more important than 'a'", "correct": false, "misconception": "ids-carry-meaning", "feedback": "No. A larger ID carries no weight." }
  ],
  "explanation": "IDs index rows in a table. All structure the model uses is learned from data."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "secret-code",
  "level": "child",
  "purpose": "check",
  "objectives": ["encode-decode"],
  "misconception": "ids-carry-meaning",
  "question": "In our secret code a = 1, b = 2 and c = 3. The program answers with the numbers 3, 1, 2. Which letters are that?",
  "options": [
    {
      "text": "c, a, b",
      "correct": true,
      "feedback": "Yes! You turned the numbers back into letters, just like the program's code book does."
    },
    {
      "text": "a, b, c",
      "correct": false,
      "feedback": "Look again: 3 comes first, and 3 is c."
    },
    {
      "text": "Three times the letter c, because 3 is the biggest",
      "correct": false, "misconception": "ids-carry-meaning",
      "feedback": "No. A bigger number is not a bigger letter; each number is just the name of one letter."
    }
  ],
  "explanation": "The code works both ways: letters become numbers for the program, and its numbers become letters again for us."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "why-numbers",
  "level": "child",
  "purpose": "check",
  "objectives": [
    "numbers-not-letters"
  ],
  "question": "Before a language model can read a text, every letter is turned into a number. Why?",
  "options": [
    {
      "text": "The model is a big calculator: it can only compute with numbers",
      "correct": true,
      "feedback": "Yes! Letters are turned into numbers going in, and numbers back into letters coming out."
    },
    {
      "text": "Numbers are shorter than letters",
      "correct": false,
      "feedback": "No. One letter becomes one number, so it is not shorter."
    },
    {
      "text": "To keep the text secret from people",
      "correct": false,
      "feedback": "No. Anyone with the code list can turn the numbers back into letters."
    }
  ],
  "explanation": "A model only does arithmetic. The tokenizer gives every character (or piece of a word) its own number."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "vocabulary-trade-off",
  "level": "college",
  "purpose": "check",
  "objectives": [
    "encode-decode"
  ],
  "question": "A character tokenizer turns \"hello\" into 5 IDs from a vocabulary of 65; a BPE tokenizer with 50,257 tokens turns it into 1 ID. Which statement is right?",
  "options": [
    {
      "text": "Both must decode back to exactly \"hello\"; the large vocabulary gives shorter sequences but more tokens to learn",
      "correct": true,
      "feedback": "Right. decode(encode(text)) = text for both; the vocabulary size trades sequence length against table size."
    },
    {
      "text": "The BPE tokenizer loses the individual letters, so the text cannot be recovered",
      "correct": false,
      "feedback": "No. Each BPE token stands for a fixed string of bytes, so decoding is exact."
    },
    {
      "text": "The character tokenizer is better because it has fewer tokens to learn and shorter sequences",
      "correct": false,
      "feedback": "It has fewer tokens, but the sequences are longer, not shorter."
    }
  ],
  "explanation": "Encoding and decoding are exact inverses for any tokenizer; the choice of vocabulary changes sequence length and what the model must learn per token."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "probe-reads-like-me",
  "level": "highschool",
  "purpose": "probe",
  "objectives": [
    "numbers-not-letters"
  ],
  "question": "A friend says: \"A chatbot reads my sentence word by word, like I do.\" What is the most accurate correction?",
  "options": [
    {
      "text": "It receives a list of numbers; each stands for a piece of text, which may be a word, part of a word or a single character",
      "correct": true,
      "feedback": "Right. The model only ever gets these numbers."
    },
    {
      "text": "It reads letter by letter, not word by word",
      "correct": false,
      "misconception": "model-sees-words",
      "feedback": "It does not read letters either. Text is turned into numbers before the model gets it."
    },
    {
      "text": "It reads words, and gives each word a number that says how important it is",
      "correct": false,
      "misconception": "ids-carry-meaning",
      "feedback": "The numbers are only labels; a larger number means nothing."
    }
  ],
  "explanation": "A tokenizer cuts the text into pieces and replaces every piece by its number. The model works with the numbers only."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "transfer-new-sign",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": [
    "numbers-not-letters"
  ],
  "question": "Someone adds the sign 🙂 to a character tokenizer; it gets the number 65. What does the model know about 🙂 before any training?",
  "options": [
    {
      "text": "Nothing: 65 is only a label; what the sign means has to be learned from text",
      "correct": true,
      "feedback": "Right. A new number is an empty label until training fills it with meaning."
    },
    {
      "text": "That it is the most important character, because it has the highest number",
      "correct": false,
      "misconception": "ids-carry-meaning",
      "feedback": "No. The size of the number says nothing."
    },
    {
      "text": "That it is a happy face, because the model sees the picture",
      "correct": false,
      "misconception": "model-sees-words",
      "feedback": "No. The model gets the number 65, not the picture."
    }
  ],
  "explanation": "IDs are labels. Everything the model knows about a token it has learned from the texts in which the token occurs."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "transfer-missing-sign",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": [
    "encode-decode"
  ],
  "question": "A tokenizer has the vocabulary a = 0, b = 1, c = 2. You want to encode \"cab!\". What happens?",
  "options": [
    {
      "text": "There is no number for \"!\": the text cannot be encoded until the vocabulary gets an entry for it",
      "correct": true,
      "feedback": "Right. Only pieces that are in the vocabulary have a number."
    },
    {
      "text": "It works: \"!\" is left out, and decoding still returns \"cab!\"",
      "correct": false,
      "feedback": "If \"!\" is left out, decoding gives \"cab\". Encoding and decoding would no longer fit together."
    },
    {
      "text": "It works: every tokenizer knows all characters",
      "correct": false,
      "feedback": "No. A tokenizer knows exactly the pieces in its vocabulary."
    }
  ],
  "explanation": "The vocabulary is the complete list of pieces the tokenizer can turn into numbers and back. Many real tokenizers avoid the problem by having an entry for every possible byte."
}
```

# Further reading

Optional deep dive after the lesson; the element does not depend on it.

- [Let's build GPT: from scratch, in code, spelled out](https://www.youtube.com/watch?v=kCc8FmEb1nY&t=0s): Andrej Karpathy introduces next-token prediction, the Tiny Shakespeare dataset and character-level vs. sub-word tokenizers (video, 0:00–0:13; highschool, college).

# Sources

Grounding: the first chapters of [^karpathy-gpt]. Learner-facing text does not refer to it.

[^karpathy-gpt]: Andrej Karpathy, "Let's build GPT: from scratch, in code, spelled out".
