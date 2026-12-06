"""Figures of the llm-basics bundle: the causal-mask triangle and the examples inside one chunk.

Usage: python3 figures/src/figures.py figures/"""
import sys
from fractions import Fraction
OUT = sys.argv[1].rstrip('/')

def t(x, y, s, cls='t-s f-ink', a='middle'):
    return f'    <text class="{cls}" x="{x}" y="{y}" text-anchor="{a}">{s}</text>\n'
def step(n, cap, inner):
    return f'  <g data-step="{n}" data-caption="{cap}">\n{inner}  </g>\n'
def svg(w, h, title, desc, base, steps):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" data-ptf-figure="1">\n'
            f'  <title>{title}</title>\n  <desc>{desc}</desc>\n  <g>\n{base}  </g>\n'
            + ''.join(step(i + 1, c, s) for i, (c, s) in enumerate(steps)) + '</svg>\n')

# --- 1. Causal mask: which positions each position may read, and the average over them ---------
T = 4
UNI = {Fraction(1, 1): '1', Fraction(1, 2): '½', Fraction(1, 3): '⅓', Fraction(1, 4): '¼'}
weights = [[Fraction(1, r + 1) if c <= r else Fraction(0) for c in range(T)] for r in range(T)]
assert all(sum(row) == 1 for row in weights)                       # every row is an average
assert all(weights[r][c] == 0 for r in range(T) for c in range(T) if c > r)   # the future gets nothing
X0, Y0, CW, CH = 118, 62, 50, 44
base = t(X0 + 2 * CW, 20, 'reads from position', 't-s f-muted') + t(8, Y0 - 12, 'position', 't-s f-muted', 'start')
for c in range(T):
    base += t(X0 + c * CW + CW / 2, 44, str(c + 1), 't-s bold f-ink')
for r in range(T):
    base += t(X0 - 14, Y0 + r * CH + 28, str(r + 1), 't-s bold f-ink', 'end')
    for c in range(T):
        base += f'    <rect class="s-line w1 f-none" x="{X0 + c * CW}" y="{Y0 + r * CH}" width="{CW}" height="{CH}"/>\n'
s1 = ''.join(f'    <rect class="f-accent-soft" x="{X0 + c * CW + 3}" y="{Y0 + r * CH + 3}" width="{CW - 6}" height="{CH - 6}" rx="3"/>\n'
             for r in range(T) for c in range(T) if c <= r)
s2 = ''.join(t(X0 + c * CW + CW / 2, Y0 + r * CH + 28, '✕', 't f-warn') for r in range(T) for c in range(T) if c > r)
s3 = ''.join(t(X0 + c * CW + CW / 2, Y0 + r * CH + 29, UNI[weights[r][c]], 't bold f-accent') for r in range(T) for c in range(T) if c <= r)
open(f'{OUT}/causal-mask-triangle.svg', 'w').write(svg(
    340, 252, 'The causal mask as a table of weights',
    'A table with four rows and four columns. Row r shows from which positions position r reads. '
    'The allowed cells form a lower triangle: position 1 reads only itself, position 2 reads 1 and 2, position 3 reads 1 to 3, '
    'position 4 reads all four. The cells above the diagonal, the future, are crossed out. With a plain average the weights are '
    '1 in row 1, ½ and ½ in row 2, ⅓ three times in row 3 and ¼ four times in row 4; every row adds up to 1.',
    base, [
        ('Each position may read itself and everything before it: the allowed cells form a triangle.', s1),
        ('The cells above the diagonal are the future. They are blocked.', s2),
        ('A plain average: every allowed cell in a row gets the same weight, and each row adds up to 1.', s3),
    ]))

# --- 2. One chunk, many examples ---------------------------------------------------------------
chunk = 'hello'
examples = [(chunk[:i], chunk[i]) for i in range(1, len(chunk))]
assert examples == [('h', 'e'), ('he', 'l'), ('hel', 'l'), ('hell', 'o')] and len(examples) == len(chunk) - 1
BX, BW, BH = 30, 34, 30
def boxes(y, text, cls, upto=None, target=None):
    s = ''
    for i, ch in enumerate(text):
        box = 'f-accent-soft' if upto is not None and i < upto else 'f-warn-soft' if i == target else 'f-none'
        s += f'    <rect class="s-line w1 {box}" x="{BX + i * BW}" y="{y}" width="{BW - 4}" height="{BH}" rx="3"/>\n'
        s += t(BX + i * BW + (BW - 4) / 2, y + 21, ch, cls if (upto is None or i <= (target if target is not None else -1)) else 't f-muted')
    return s
base = t(BX, 22, 'one chunk of 5 characters', 't-s f-muted', 'start') + boxes(32, chunk, 't bold f-ink')
steps = []
for n, (ctx, tgt) in enumerate(examples):
    y = 84 + n * 42
    inner = boxes(y, chunk, 't f-ink', upto=len(ctx), target=len(ctx))
    inner += t(BX + 5 * BW + 14, y + 20, f'{ctx} → {tgt}', 't-s bold f-ink', 'start')
    cap = (f'Example {n + 1}: after “{ctx}”, the right next character is “{tgt}”.' if n < 3 else
           f'Example 4: after “{ctx}”, the right next character is “{tgt}”. Five characters, four examples.')
    steps.append((cap, inner))
open(f'{OUT}/chunk-examples.svg', 'w').write(svg(
    340, 262, 'One chunk of text holds many training examples',
    'The chunk “hello” has 5 characters. It contains 4 examples of guessing the next character, one for every length of the '
    'text so far: h → e, he → l, hel → l, hell → o. In each row the characters seen so far are shaded and the character to '
    'guess is marked. A chunk of T + 1 characters always gives T examples.',
    base, steps))

# --- German translations: the same steps, words only ---------------------------------------------
DE = {
    'causal-mask-triangle': [
        ('The causal mask as a table of weights', 'Die kausale Maske als Tabelle von Gewichten'),
        ('A table with four rows and four columns. Row r shows from which positions position r reads. '
         'The allowed cells form a lower triangle: position 1 reads only itself, position 2 reads 1 and 2, position 3 reads 1 to 3, '
         'position 4 reads all four. The cells above the diagonal, the future, are crossed out. With a plain average the weights are '
         '1 in row 1, ½ and ½ in row 2, ⅓ three times in row 3 and ¼ four times in row 4; every row adds up to 1.',
         'Eine Tabelle mit vier Zeilen und vier Spalten. Zeile r zeigt, von welchen Positionen Position r liest. '
         'Die erlaubten Zellen bilden ein unteres Dreieck: Position 1 liest nur sich selbst, Position 2 liest 1 und 2, Position 3 liest 1 bis 3, '
         'Position 4 liest alle vier. Die Zellen über der Diagonale, die Zukunft, sind durchgestrichen. Beim einfachen Durchschnitt sind die Gewichte '
         '1 in Zeile 1, ½ und ½ in Zeile 2, dreimal ⅓ in Zeile 3 und viermal ¼ in Zeile 4; jede Zeile ergibt zusammen 1.'),
        ('>reads from position<', '>liest von Position<'), ('>position<', '>Position<'),
        ('Each position may read itself and everything before it: the allowed cells form a triangle.',
         'Jede Position darf sich selbst und alles davor lesen: Die erlaubten Zellen bilden ein Dreieck.'),
        ('The cells above the diagonal are the future. They are blocked.', 'Die Zellen über der Diagonale sind die Zukunft. Sie sind gesperrt.'),
        ('A plain average: every allowed cell in a row gets the same weight, and each row adds up to 1.',
         'Ein einfacher Durchschnitt: Jede erlaubte Zelle einer Zeile bekommt dasselbe Gewicht, und jede Zeile ergibt zusammen 1.'),
    ],
    'chunk-examples': [
        ('One chunk of text holds many training examples', 'Ein Textstück enthält viele Trainingsbeispiele'),
        ('The chunk “hello” has 5 characters. It contains 4 examples of guessing the next character, one for every length of the '
         'text so far: h → e, he → l, hel → l, hell → o. In each row the characters seen so far are shaded and the character to '
         'guess is marked. A chunk of T + 1 characters always gives T examples.',
         'Das Textstück „hello“ hat 5 Zeichen. Es enthält 4 Beispiele für das Raten des nächsten Zeichens, eines für jede Länge des '
         'bisherigen Textes: h → e, he → l, hel → l, hell → o. In jeder Zeile sind die bisher gesehenen Zeichen hinterlegt, und das zu '
         'ratende Zeichen ist markiert. Ein Stück aus T + 1 Zeichen ergibt immer T Beispiele.'),
        ('>one chunk of 5 characters<', '>ein Textstück aus 5 Zeichen<'),
        ('Example 4: after “hell”, the right next character is “o”. Five characters, four examples.',
         'Beispiel 4: Nach „hell“ ist das richtige nächste Zeichen „o“. Fünf Zeichen, vier Beispiele.'),
    ] + [(f'Example {n + 1}: after “{c}”, the right next character is “{g}”.', f'Beispiel {n + 1}: Nach „{c}“ ist das richtige nächste Zeichen „{g}“.')
         for n, (c, g) in enumerate(examples[:3])],
}
for name, pairs in DE.items():
    s = open(f'{OUT}/{name}.svg').read()
    for en, de in pairs:
        assert s.count(en) == 1, (name, en[:40])
        s = s.replace(en, de)
    open(f'{OUT}/{name}.de.svg', 'w').write(s)
