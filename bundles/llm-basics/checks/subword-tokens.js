// Recomputes the answers of elements/subword-tokens.md (ptf-spec SPEC.md §7.1).

const TEXT = "that hat that cat that mat";

// One BPE merge: replaces every occurrence of the pair (a, b) by one token.
function merge(tokens, a, b) {
  const out = [];
  for (let i = 0; i < tokens.length; i++) {
    if (i < tokens.length - 1 && tokens[i] === a && tokens[i + 1] === b) { out.push(a + b); i++; }
    else out.push(tokens[i]);
  }
  return out;
}

// The most frequent adjacent pair and its count; fails on a tie, so the example stays unambiguous.
function topPair(tokens) {
  const counts = new Map();
  for (let i = 0; i < tokens.length - 1; i++) {
    const key = JSON.stringify([tokens[i], tokens[i + 1]]);
    counts.set(key, (counts.get(key) ?? 0) + 1);
  }
  const sorted = [...counts.entries()].sort((x, y) => y[1] - x[1]);
  ptf.assert(sorted[0][1] > sorted[1][1], "the most frequent pair is unique");
  return { pair: JSON.parse(sorted[0][0]), count: sorted[0][1] };
}

function utf8Bytes(text) {
  let n = 0;
  for (const ch of text) {
    const cp = ch.codePointAt(0);
    n += cp < 0x80 ? 1 : cp < 0x800 ? 2 : cp < 0x10000 ? 3 : 4;
  }
  return n;
}

check("first-merge", () => {
  const start = [...TEXT];
  ptf.assert(start.length === 26, "26 characters");
  const top = topPair(start);
  ptf.assert(top.pair.join("") === "at" && top.count === 6, "\"at\" is the most frequent pair, 6 times");
  return merge(start, "a", "t").length;
});

check("transfer-second-merge", () => {
  const one = merge([...TEXT], "a", "t");
  const top = topPair(one);
  ptf.assert(top.pair[0] === "at" && top.pair[1] === " " && top.count === 5, "\"at\" + space is next, 5 times");
  return merge(one, "at", " ").length;
});

check("utf8-bytes", () => utf8Bytes("naïve café"));
check("vocab-after-merges", () => 256 + 1000);

fact("256 bytes + 50,000 merges + 1 special token = 50,257 entries", () => 256 + 50000 + 1 === 50257);
fact("three merges: 26 → 20 → 15 → 11 tokens", () => {
  let t = [...TEXT];
  const sizes = [];
  for (let i = 0; i < 3; i++) { const { pair } = topPair(t); t = merge(t, pair[0], pair[1]); sizes.push(t.length); }
  return sizes.join(",") === "20,15,11" && t.join("|") === "t|hat |hat |t|hat |c|at |t|hat |m|at";
});
fact("é and ï take 2 bytes, € 3, an emoji 4", () => utf8Bytes("é") === 2 && utf8Bytes("ï") === 2 && utf8Bytes("€") === 3 && utf8Bytes("🙂") === 4);
