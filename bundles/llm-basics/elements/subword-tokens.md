---
type: Learning Element
ptf_version: "0.1"
id: ptf:el/llm-basics/subword-tokens
title: Subword tokens
description: Real language models cut text into word pieces found by merging the most frequent pair again and again; this explains what a token costs and several oddities of chat models.
lang: en
levels: [highschool, college]
objectives:
  - id: merge-pairs
    text: Carry out the first merges of byte-pair encoding on a short text and say how the vocabulary and the length of the text change.
    criteria:
      highschool: "Merges a given pair in a short text, counts the tokens left and says that the vocabulary grew by one entry."
      college: "Starts from UTF-8 bytes, computes vocabulary sizes from the number of merges and explains how a new text is encoded and decoded."
  - id: why-subwords
    text: Explain why real models use word pieces instead of single characters or whole words.
    criteria:
      highschool: "Names the problem of characters (long sequences) and of whole words (huge vocabulary, unknown words) and how pieces avoid both."
      college: "Explains the trade-off behind the vocabulary size in terms of sequence length, table sizes and how often each token is seen."
  - id: token-quirks
    text: Explain typical oddities of language models (spelling, long numbers, other languages, special tokens) from the way text is cut into tokens.
    criteria:
      highschool: "Explains one oddity, such as miscounted letters, from the fact that the model gets one number per piece."
      college: "Explains leading spaces, irregular cuts of numbers and special tokens, and what they mean for writing prompts."
terms:
  introduces: [byte, subword token, byte-pair encoding, special token]
  requires: [token, tokenizer, vocabulary]
tags: [llm, tokenizer, bpe, subword]
about:
  - wikidata: Q860962
    label: byte-pair encoding
requires:
  - ptf:el/llm-basics/tokenizer
leads_to:
  - ptf:el/llm-basics/training-examples
duration_min: { highschool: 15, college: 20 }
simulators:
  - ref: ptf:sim/merge-the-pair@^1.0.0
    station: merge-the-pair
    levels: [highschool, college]
    role: explore
    note: "Same text and same three merges as the worked example in this element (26 → 20 → 15 → 11 tokens). College: this is byte-pair encoding; real tokenizers start from the 256 byte values and merge tens of thousands of times."
    use_when: "the learner should carry out the first merges themselves, or asks where word pieces come from"
media:
  - id: bpe-merges
    kind: video
    title: "BPE: merge the most frequent pair"
    src: media/bpe-merges.mp4
    sha256: 2e0142b200f374842854cb2f14b6b08dff1a7ea6b6d2043c83bf94612562f28e
    bytes: 923360
    duration_s: 29.1
    transcript: media/bpe-merges.vtt
    language: en-GB
    generator: { tool: manim-community 0.22.1, script: media/src/llm_clips.py }
    license: CC-BY-SA-4.0
    objectives: [merge-pairs]
    levels: [highschool, college]
    use_when: After the learner has merged a pair by hand, to see the same procedure on a small word list with counts (snow, now, no, know, snowy).
  - id: bpe-merges-de
    kind: video
    title: "BPE: das häufigste Paar verschmelzen"
    src: media/bpe-merges.de.mp4
    sha256: 1f30ca87f430da5710d2dc25a356dd96abce33f49b07d3856d8aebac02439af4
    bytes: 945099
    duration_s: 29.1
    transcript: media/bpe-merges.de.vtt
    language: de
    generator: { tool: manim-community 0.22.1, script: media/src/llm_clips.py }
    license: CC-BY-SA-4.0
    objectives: [merge-pairs]
    levels: [highschool, college]
    use_when: Same clip in German. After the learner has merged a pair by hand.
sources:
  - id: karpathy-tokenizer
    resource: https://www.youtube.com/watch?v=zduSFxRajkE
    title: "Andrej Karpathy: Let's build the GPT Tokenizer"
generated: { by: claude/fable-5.2, at: 2026-12-06T12:30:00Z }
status: draft
version: 0.2.0
license: CC-BY-SA-4.0
---

# Introduction

- The tokenizer of the previous step gave every character its own number. Real language models cut text into larger pieces.
- This step shows how those pieces are found: by counting which two neighbours occur together most often and merging them, again and again.
- Afterwards the learner can do such merges by hand, say why pieces beat both characters and whole words, and explain why chat models stumble over spelling and long numbers.

# Core

Real language models use tokens that are pieces of words. The pieces are
not chosen by people: a program counts which two neighbouring tokens occur
together most often in a large text, merges that pair into one new token,
and repeats this many thousands of times. Frequent words end up as a single
token, rare words as several pieces. The model only ever gets the numbers
of the pieces, never the letters inside them.

# Key facts

- Every text is stored as **bytes**, numbers from 0 to 255 (UTF-8). An English letter is 1 byte, é or ï 2 bytes, € 3 bytes, most emoji 4 bytes.
- **Byte-pair encoding** (BPE) starts with a vocabulary of the 256 bytes. One **merge**: find the most frequent pair of neighbouring tokens, give it a new number, replace the pair everywhere. Each merge adds one entry to the vocabulary and makes the text shorter in tokens.
- The number of merges is chosen by people; it sets the vocabulary size. GPT-2: 256 bytes + 50,000 merges + 1 special token = 50,257 entries. Newer GPT models use about 100,000.
- Encoding a new text applies the learned merges in the order in which they were learned. Decoding joins the bytes of all tokens. The round trip is exact; nothing is lost.
- Because the 256 bytes stay in the vocabulary, any text can be encoded, also words and signs that never occurred before.
- Rule of thumb for English: one token is about 4 characters, 100 tokens are about 75 words. Text in languages that were rare in the tokenizer's training text needs more tokens.
- A space usually belongs to the piece that follows it: "hello" and " hello" are different tokens.
- **Special tokens** are extra entries that do not come from merging. They mark structure: the end of a document, or whose turn it is in a chat.
- The model gets one number per token and cannot look inside it. Spelling, counting letters, reversing a word and digit-by-digit arithmetic are therefore harder than they look.
- Trade-off: more merges give shorter sequences but a larger vocabulary, so larger tables at the model's input and output and fewer training examples per token.

# Level: highschool

<!-- ptf:text v1 -->

Imagine you have to copy a long text by hand and may invent one new sign
that stands for two letters in a row. Which two letters would you pick?
The pair that occurs most often, because every one of its places gets
shorter. Now invent a second sign, a third, and keep going: that is how
real language models get their tokens.

The method is called **byte-pair encoding**. A computer stores every text
as a row of small numbers called **bytes**; an English letter is one byte.
At the start every byte is a token. Then comes a **merge**: the program
counts all pairs of neighbours, takes the most frequent pair and replaces
it everywhere by one new token. Take "that hat that cat that mat", 26
tokens when every character counts. The pair "at" occurs six times. After
merging it, 20 tokens are left, and the vocabulary has one entry more. In
the next round the new "at" may itself be part of the most frequent pair,
so the pieces grow: "at", then "at" with the space behind it, and so on.

After tens of thousands of merges on a huge text, frequent words such as
"the" are a single token, and rare words are a few pieces. Such a piece is
called a **subword token**. That is the sweet spot: single characters
would make every text very long, and whole words would need millions of
entries and still fail on a word nobody has seen. With pieces, any new
word can be written, in the worst case byte by byte. Some entries are not
text at all: a **special token** marks, for example, where a document ends.

One consequence is easy to observe. The model gets one number per piece
and cannot look inside. Asked how many r's there are in "strawberry", it
has two or three numbers in front of it, not ten letters. Long numbers are
cut into irregular chunks of digits, which makes arithmetic harder, and
languages that were rare in the text used for counting need more pieces
per word.

# Level: college

<!-- ptf:text v1 -->

Before reading on: "that hat that cat that mat" has 26 characters. If you
may replace one pair of neighbouring characters by a new symbol, which pair
shortens it most, and by how much? ("at": six occurrences, 20 symbols left.)

**Byte-pair encoding** (BPE) does exactly this, starting from **bytes**.
Text is encoded as UTF-8, so every string is a sequence of integers from 0
to 255, and the initial vocabulary has 256 entries. Training the tokenizer
repeats one **merge** step: count all adjacent pairs, take the most
frequent one, assign it the next free ID (256, 257, …) and replace every
occurrence. After n merges the vocabulary has 256 + n entries; GPT-2 uses
50,000 merges plus one **special token** for the end of a document, hence
50,257. The results are **subword tokens**: frequent words in one piece,
rare words in several.

To encode a new text, convert it to bytes and apply the learned merges in
the order they were learned; to decode, concatenate the bytes of the
tokens and read them as UTF-8. The round trip is exact. Practical
tokenizers first split the text into chunks (words, numbers, punctuation,
with a leading space attached to the word that follows) and merge only
inside a chunk, which is why "hello" and " hello" are different tokens.
Special tokens are added outside this procedure and carry structure: the
end of a document, or the boundaries of the turns in a chat.

The number of merges is a design decision. More merges compress text into
fewer tokens, so more text fits into the context window, but the embedding
table and the output layer grow by one row per token and every rare token
is seen less often in training. Everything downstream inherits the cut:
the model receives one ID per token, so the characters inside a token are
not directly visible (spelling, counting letters), digits are grouped
irregularly (arithmetic), and text in languages that were rare in the
tokenizer's training data takes more tokens for the same content.

# Misconceptions

- **tokens-are-syllables**: Tokens follow syllables or word stems, the way a linguist would cut → the pieces come from counting frequent pairs in a text; a cut can fall anywhere.
- **model-sees-letters**: The model can see the letters inside a token → it gets one number per token; what the piece is made of has to be learned indirectly.
- **one-word-one-token**: Every word is one token, in every language → frequent English words often are; rare words, long numbers and text in many other languages take several tokens.
- **merging-loses-text**: Merging pairs throws information away → every token stands for a fixed row of bytes, so decoding gives back the exact text.

# Questions

```ptf-question
{
  "kind": "multiple_choice",
  "id": "warmup-new-sign",
  "level": "highschool",
  "purpose": "warmup",
  "question": "A long text is written with single letters. You may invent one new sign that stands for two letters in a row, and write it wherever those two letters occur. Which pair do you choose to make the text as short as possible?",
  "options": [
    {
      "text": "The pair that occurs most often in the text",
      "correct": true,
      "feedback": "Yes. Every place where the pair occurs gets one sign shorter."
    },
    {
      "text": "The rarest pair",
      "correct": false,
      "feedback": "A rare pair saves almost nothing."
    },
    {
      "text": "The first two letters of the text",
      "correct": false,
      "feedback": "They may occur only once; then the text gets shorter by a single sign."
    }
  ],
  "explanation": "Replacing the most frequent pair saves the most. Doing this again and again is the whole idea of this step."
}
```

```ptf-question
{
  "kind": "estimate_number",
  "id": "first-merge",
  "level": "highschool",
  "purpose": "check",
  "objectives": [
    "merge-pairs"
  ],
  "question": "The text is \"that hat that cat that mat\": 26 characters, spaces included, each one a token. The pair \"at\" is merged into one new token everywhere. How many tokens does the text have afterwards?",
  "answer": 20,
  "tolerance": 0,
  "unit": "tokens",
  "hints": [
    "Count how often \"at\" occurs: once in each of the six words.",
    "Every merged pair saves one token: 26 − 6."
  ],
  "explanation": "\"at\" occurs 6 times. Each time two tokens become one, so 26 − 6 = 20 tokens remain, and the vocabulary has one more entry."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "why-pieces",
  "level": "highschool",
  "purpose": "check",
  "objectives": [
    "why-subwords"
  ],
  "question": "Why do real language models cut text into word pieces instead of single characters or whole words?",
  "options": [
    {
      "text": "Pieces keep a text short in tokens and can still spell any word, even one never seen before",
      "correct": true,
      "feedback": "Right: shorter than characters, more flexible than whole words."
    },
    {
      "text": "Because the pieces are syllables, and syllables carry the meaning",
      "correct": false,
      "misconception": "tokens-are-syllables",
      "feedback": "The pieces come from counting frequent pairs. They often do not match syllables at all."
    },
    {
      "text": "Because whole words cannot be turned into numbers",
      "correct": false,
      "feedback": "They can. The trouble is that there are far too many words, and new ones keep appearing."
    }
  ],
  "explanation": "Characters give very long sequences; whole words give a huge vocabulary with gaps. Word pieces sit in between."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "count-letters",
  "level": "highschool",
  "purpose": "check",
  "objectives": [
    "token-quirks"
  ],
  "question": "A chatbot is asked how many times the letter r occurs in \"strawberry\" and gets it wrong. What explains that best?",
  "options": [
    {
      "text": "It receives the word as a few tokens, each one a single number, and does not see the letters inside them",
      "correct": true,
      "feedback": "Right. Which letters a token contains is something the model has to pick up indirectly."
    },
    {
      "text": "It reads the word letter by letter but loses count",
      "correct": false,
      "misconception": "model-sees-letters",
      "feedback": "It never gets the single letters, only the numbers of the pieces."
    },
    {
      "text": "The word did not occur in its training text",
      "correct": false,
      "feedback": "It occurred often. The difficulty is the cut into pieces, not a missing word."
    }
  ],
  "explanation": "A token is one number. The model cannot look inside it, so questions about single letters are harder than they seem."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "probe-new-word",
  "level": "highschool",
  "purpose": "probe",
  "objectives": [
    "why-subwords"
  ],
  "question": "A model whose vocabulary consists of word pieces meets a brand-new word, say \"flurbish\". What happens?",
  "options": [
    {
      "text": "The word is cut into several smaller pieces that are in the vocabulary, down to single bytes if necessary",
      "correct": true,
      "feedback": "Right. There is always a way to write a word with smaller pieces."
    },
    {
      "text": "It cannot be processed, because every word needs a token of its own",
      "correct": false,
      "misconception": "one-word-one-token",
      "feedback": "Words do not need their own token; several pieces together do the job."
    },
    {
      "text": "It becomes one new token on the spot",
      "correct": false,
      "feedback": "The vocabulary is fixed once the tokenizer has been built."
    }
  ],
  "explanation": "Because the single bytes always stay in the vocabulary, any text can be written, however unusual."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "transfer-long-number",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": [
    "token-quirks"
  ],
  "question": "Why do language models often find it hard to calculate with long numbers such as 48,271,936?",
  "options": [
    {
      "text": "The digits are cut into chunks in an irregular way, so the model does not get one tidy digit per token",
      "correct": true,
      "feedback": "Right. One number may be cut 48 | 271 | 936, the next one quite differently."
    },
    {
      "text": "It sees every digit separately but has no calculator",
      "correct": false,
      "misconception": "model-sees-letters",
      "feedback": "It usually does not get single digits, but chunks of several digits as one token each."
    },
    {
      "text": "Numbers are not in the vocabulary",
      "correct": false,
      "feedback": "They are: digits and many groups of digits have tokens."
    }
  ],
  "explanation": "Written arithmetic works digit by digit. Tokens made of irregular groups of digits make that pattern hard to learn."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "transfer-other-language",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": [
    "token-quirks"
  ],
  "question": "The same sentence is written in English and in Finnish. A tokenizer whose merges were learned mostly from English text will usually …",
  "options": [
    {
      "text": "… need more tokens for the Finnish sentence, because fewer of its letter sequences were frequent enough to be merged",
      "correct": true,
      "feedback": "Right. Merges follow the text they were counted on."
    },
    {
      "text": "… need the same number of tokens: one per word in any language",
      "correct": false,
      "misconception": "one-word-one-token",
      "feedback": "A word is one token only if its letters were merged all the way, which happens for frequent words of the training text."
    },
    {
      "text": "… fail, because Finnish letters are missing from the vocabulary",
      "correct": false,
      "feedback": "Nothing is missing: every byte has an entry. The text only needs more tokens."
    }
  ],
  "explanation": "Text in a language that was rare in the tokenizer's training text is cut into more and smaller pieces. It costs more and fills the context window faster."
}
```

```ptf-question
{
  "kind": "estimate_number",
  "id": "transfer-second-merge",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": [
    "merge-pairs"
  ],
  "question": "After the pair \"at\" was merged, the text \"that hat that cat that mat\" has 20 tokens. Next, the new token \"at\" followed by a space is merged into one token. How many tokens are left?",
  "answer": 15,
  "tolerance": 0,
  "unit": "tokens",
  "hints": [
    "Which of the six words are followed by a space?",
    "Five of the six: every word except the last. 20 − 5."
  ],
  "explanation": "\"at\" is followed by a space after five of the six words, so five more tokens are saved: 20 − 5 = 15."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "transfer-two-teams",
  "level": "highschool",
  "purpose": "transfer",
  "objectives": [
    "why-subwords"
  ],
  "question": "Team A uses single characters as tokens, team B uses whole words. Which problems do they run into?",
  "options": [
    {
      "text": "A: very long sequences. B: a huge vocabulary, and no way to write a word that is not in it",
      "correct": true,
      "feedback": "Right. Word pieces avoid both."
    },
    {
      "text": "A: cannot write rare words. B: sequences that are too long",
      "correct": false,
      "feedback": "The other way round: characters can write anything, and whole words give short sequences."
    },
    {
      "text": "Neither has a problem; how text is cut does not matter to the model",
      "correct": false,
      "feedback": "It matters: it decides how much text fits into the model and how much there is to learn per token."
    }
  ],
  "explanation": "The size of the vocabulary trades the length of the sequences against how much the model has to learn per token."
}
```

```ptf-question
{
  "kind": "estimate_number",
  "id": "utf8-bytes",
  "level": "college",
  "purpose": "check",
  "objectives": [
    "merge-pairs"
  ],
  "question": "How many bytes does the text \"naïve café\" take in UTF-8? The letters ï and é take 2 bytes each, every other character, the space included, takes 1.",
  "answer": 12,
  "tolerance": 0,
  "unit": "bytes",
  "hints": [
    "The text has 10 characters.",
    "Eight of them take 1 byte, two take 2: 8 + 2 · 2."
  ],
  "explanation": "10 characters, two of them with 2 bytes: 8 + 4 = 12 bytes. Byte-pair encoding starts from these 12 numbers, not from 10 letters."
}
```

```ptf-question
{
  "kind": "estimate_number",
  "id": "vocab-after-merges",
  "level": "college",
  "purpose": "check",
  "objectives": [
    "merge-pairs"
  ],
  "question": "Byte-pair encoding starts with the 256 possible bytes. How many entries does the vocabulary have after 1,000 merges, without special tokens?",
  "answer": 1256,
  "tolerance": 0,
  "unit": "entries",
  "hints": [
    "Every merge adds exactly one entry.",
    "256 + 1,000."
  ],
  "explanation": "Each merge creates one new token: 256 + 1,000 = 1,256."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "gpt2-number",
  "level": "college",
  "purpose": "check",
  "objectives": [
    "merge-pairs"
  ],
  "question": "GPT-2's vocabulary has 50,257 entries. How is this number made up?",
  "options": [
    {
      "text": "256 bytes + 50,000 merges + 1 special token",
      "correct": true,
      "feedback": "Right: 256 + 50,000 + 1 = 50,257."
    },
    {
      "text": "The 50,257 most frequent English words",
      "correct": false,
      "misconception": "one-word-one-token",
      "feedback": "The entries are pieces found by merging, many of them parts of words."
    },
    {
      "text": "One entry for every character that occurred in the training text",
      "correct": false,
      "feedback": "The start is the 256 bytes, not the characters, and most entries come from merges."
    }
  ],
  "explanation": "A byte-level vocabulary is the 256 bytes, one entry per merge, plus the special tokens."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "more-merges",
  "level": "college",
  "purpose": "check",
  "objectives": [
    "why-subwords"
  ],
  "question": "A team doubles the number of merges when it builds its tokenizer. What changes for the model?",
  "options": [
    {
      "text": "Texts get shorter in tokens, but the tables at the input and output grow, and each rare token is seen less often in training",
      "correct": true,
      "feedback": "Right: that is the trade-off behind the choice of vocabulary size."
    },
    {
      "text": "Texts get longer in tokens, because there are more tokens to choose from",
      "correct": false,
      "feedback": "More merges mean longer pieces, so fewer tokens per text."
    },
    {
      "text": "Nothing but the speed of the tokenizer",
      "correct": false,
      "feedback": "The vocabulary size sets the size of the model's first and last layer and the length of every input."
    }
  ],
  "explanation": "More merges: shorter sequences, more to learn per token. Fewer merges: the opposite."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "leading-space",
  "level": "college",
  "purpose": "check",
  "objectives": [
    "token-quirks"
  ],
  "question": "In GPT-style tokenizers, \"hello\" at the start of a text and \" hello\" after a space are …",
  "options": [
    {
      "text": "… two different tokens, because the space is merged into the piece that follows it",
      "correct": true,
      "feedback": "Right. That is also why a prompt that ends in a space puts the model in an unusual situation."
    },
    {
      "text": "… the same token; spaces are removed before the text is cut",
      "correct": false,
      "feedback": "Spaces are kept, otherwise the text could not be restored exactly."
    },
    {
      "text": "… the same to the model, since it sees the letters h, e, l, l, o in both",
      "correct": false,
      "misconception": "model-sees-letters",
      "feedback": "It sees two different numbers and has to learn that they mean nearly the same."
    }
  ],
  "explanation": "Frequent words exist in several versions: with and without a leading space, capitalised or not. Each is its own token."
}
```

```ptf-question
{
  "kind": "multiple_choice",
  "id": "special-token",
  "level": "college",
  "purpose": "check",
  "objectives": [
    "token-quirks"
  ],
  "question": "What is a special token such as \"end of text\"?",
  "options": [
    {
      "text": "An extra entry in the vocabulary that never comes from merging text; it marks structure, such as the end of a document or whose turn it is in a chat",
      "correct": true,
      "feedback": "Right. It is added by hand and handled outside the merging."
    },
    {
      "text": "A very frequent word that got a token of its own through merging",
      "correct": false,
      "feedback": "Frequent words do get their own tokens, but those are ordinary tokens."
    },
    {
      "text": "A token the model invents while it writes",
      "correct": false,
      "feedback": "The model can only produce entries of its fixed vocabulary."
    }
  ],
  "explanation": "Special tokens carry structure instead of text. Chat models use them to separate the turns of user and assistant."
}
```

# Examples

- Analogy: shorthand. A secretary invents short signs for the phrases that come up most often. It breaks down in one respect: shorthand signs are chosen by a person for their meaning, BPE pieces by a count, with no regard to meaning.
- Worked example, three merges on "that hat that cat that mat" (26 tokens, each character one token; ␣ stands for the space):
  1. Most frequent pair: a + t, 6 times → new token "at". 20 tokens left.
  2. Most frequent pair now: "at" + ␣, 5 times → new token "at␣". 15 tokens left.
  3. Most frequent pair now: h + "at␣", 4 times → new token "hat␣". 11 tokens left: t, hat␣, hat␣, t, hat␣, c, at␣, t, hat␣, m, at.
  The vocabulary grew by three entries, and the text shrank from 26 to 11 tokens.

# Further reading

Optional deep dive after the lesson; the element does not depend on it.

- [Let's build the GPT Tokenizer](https://www.youtube.com/watch?v=zduSFxRajkE): Andrej Karpathy builds a byte-pair tokenizer in Python step by step and shows where tokenization causes odd model behaviour (video, about two hours; college).

# Sources

Grounding: [^karpathy-tokenizer]. Learner-facing text does not refer to it.

[^karpathy-tokenizer]: Andrej Karpathy, "Let's build the GPT Tokenizer".
