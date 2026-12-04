"""Short explainer videos for the llm-basics bundle, made with Manim Community (MIT).

Render (from this folder, needs manim 0.22, LaTeX, dvisvgm and ffmpeg):
    ./render.sh            # all clips, English and German
Each scene writes its captions as WebVTT next to the video (env PTF_VTT), with the
cue times taken from the animation itself. Every number shown is computed here and
checked with assert against the element's Key facts before anything is drawn.
"""
import math
import os

from manim import *

LANG = os.environ.get("PTF_LANG", "en")
DE = LANG == "de"

config.pixel_width, config.pixel_height = 720, 900   # portrait, phone-friendly
config.frame_width, config.frame_height = 8, 10
config.background_color = "#FBFAF7"
INK, MUTED, EXP, LIN, HI, BAD = "#1F2328", "#6B7280", "#C2410C", "#2563EB", "#047857", "#B91C1C"
Tex.set_default(color=INK)
MathTex.set_default(color=INK)


def num(v, nd=1):
    """A number as LaTeX, with a decimal comma in German."""
    s = f"{v:.{nd}f}"
    return s.replace(".", "{,}") if DE else s


def txt(v, nd=1):
    """A number for captions, with a decimal comma in German."""
    s = f"{v:.{nd}f}"
    return s.replace(".", ",") if DE else s


def T(en, de):
    return de if DE else en


def vec(*xs, nd=0):
    """A vector or point as LaTeX: (3, 4) in English, (3 | 4) in German, where the comma is the decimal sign."""
    return "(" + (r" \mid " if DE else ",\ ").join(num(x, nd if x != int(x) or nd == 0 else 0) for x in xs) + ")"


def vtxt(*xs):
    """The same for captions."""
    return "(" + (" | " if DE else ", ").join(txt(x, 0 if x == int(x) else 1) for x in xs) + ")"


class Clip(Scene):
    """Title at the top, captions collected as cues."""

    slow = 1.0   # a scene with more caption text waits longer, so captions stay readable

    def wait(self, duration=1.0, *args, **kwargs):
        return super().wait(duration * self.slow, *args, **kwargs)

    def setup(self):
        self.cues = []

    def cue(self, en, de):
        self.cues.append((self.renderer.time, T(en, de)))

    def title(self, en, de):
        t = Tex(T(en, de), font_size=44)
        t.set(width=min(t.width, 7.6)).to_edge(UP, buff=0.4)
        self.play(Write(t), run_time=0.8)
        return t

    def tear_down(self):
        path = os.environ.get("PTF_VTT")
        if not path:
            return
        end = self.renderer.time
        stamp = lambda s: f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{s % 60:06.3f}"
        out = ["WEBVTT", ""]
        for i, (t, text) in enumerate(self.cues):
            nxt = self.cues[i + 1][0] if i + 1 < len(self.cues) else end
            out += [str(i + 1), f"{stamp(t)} --> {stamp(nxt)}", text, ""]
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(out))


def axes(xr, yr, xl=6.2, yl=5.6, numbers=True, nd=0, xnd=0):
    """nd / xnd: decimal places of the y / x axis numbers."""
    dn = lambda k: dict(decimal_number_config=dict(color=MUTED, num_decimal_places=k))
    return Axes(x_range=xr, y_range=yr, x_length=xl, y_length=yl, tips=False,
                axis_config=dict(color=MUTED, font_size=26, include_numbers=numbers),
                x_axis_config=dn(xnd), y_axis_config=dn(nd))


def axis_label(ax, x, y):
    """Small axis names: x at the right end, y at the top."""
    xl = MathTex(x, font_size=30, color=MUTED).next_to(ax.x_axis.get_right(), DOWN, buff=0.3)
    yl = MathTex(y, font_size=30, color=MUTED).next_to(ax.y_axis.get_top(), RIGHT, buff=0.15)
    return VGroup(xl, yl)


PACE = 1.8   # waits are stretched so a caption can be read before the next one


class Num(DecimalNumber):
    """A live number (fast, no LaTeX per frame) with a decimal comma in German."""

    def __init__(self, *args, color=INK, **kwargs):
        super().__init__(*args, color=color, **kwargs)

    def _get_num_string(self, number):
        s = super()._get_num_string(number)
        return s.replace(".", ",") if DE else s


# ---------------------------------------------------------------- temperature (softmax with T)
LOGITS = [2, 1, 0]


def soft_t(T_, z=LOGITS):
    e = [math.exp(v / T_) for v in z]
    return [v / sum(e) for v in e]


assert [round(100 * p, 1) for p in soft_t(1)] == [66.5, 24.5, 9.0]
assert [round(100 * p, 1) for p in soft_t(0.5)] == [86.7, 11.7, 1.6]
assert [round(100 * p, 1) for p in soft_t(2)] == [50.6, 30.7, 18.6]
assert soft_t(0.1)[0] > 0.9999 and [round(100 * p) for p in soft_t(5)] == [40, 33, 27]


class Temperature(Clip):
    def construct(self):
        self.cue("A model scores three possible next words: blue 2, clear 1, green 0.",
                 "Ein Modell bewertet drei mögliche nächste Wörter: blau 2, klar 1, grün 0.")
        self.title("Temperature: sharp or flat", "Temperatur: spitz oder flach")
        prompt = Tex(T(r"``The sky is \dots''", r"\glqq Der Himmel ist \dots\grqq"), font_size=40, color=MUTED).move_to(UP * 3.5)
        words = T(["blue", "clear", "green"], ["blau", "klar", "grün"])
        H, base, xs = 3.3, DOWN * 1.2, [-2.2, 0, 2.2]
        floor = Line(LEFT * 3.4 + base, RIGHT * 3.4 + base, color=MUTED, stroke_width=3)
        names = VGroup(*[Tex(w, font_size=36).move_to(base + RIGHT * x + DOWN * 0.4) for w, x in zip(words, xs)])
        zs = VGroup(*[MathTex(rf"z = {z}", font_size=30, color=MUTED).move_to(base + RIGHT * x + DOWN * 0.95) for z, x in zip(LOGITS, xs)])
        self.play(FadeIn(prompt), Create(floor), FadeIn(names), FadeIn(zs), run_time=1.0)
        t = ValueTracker(1.0)
        cols = [HI, LIN, EXP]

        def bars():
            ps = soft_t(t.get_value())
            g = VGroup()
            for p, x, c in zip(ps, xs, cols):
                g.add(Rectangle(width=1.3, height=max(p * H, 0.001), stroke_width=0, fill_color=c, fill_opacity=0.8)
                      .move_to(base + RIGHT * x, aligned_edge=DOWN))
            return g
        bar = always_redraw(bars)
        labs = VGroup(*[Num(100 * p, num_decimal_places=1, unit=r"\%", font_size=34) for p in soft_t(1)])
        for k, lab in enumerate(labs):
            lab.add_updater(lambda m, k=k: m.set_value(100 * soft_t(t.get_value())[k]).next_to(bar[k], UP, buff=0.12))
        tread = VGroup(MathTex("T =", font_size=44), Num(1.0, num_decimal_places=1, font_size=44)).arrange(RIGHT, buff=0.2)
        tread.move_to(UP * 2.75)
        tread[1].add_updater(lambda m: m.set_value(t.get_value()).next_to(tread[0], RIGHT, buff=0.2))
        form = MathTex(r"p_i = \frac{e^{z_i/T}}{\sum_j e^{z_j/T}}", font_size=40).move_to(DOWN * 3.65)
        self.cue("Softmax at temperature T = 1: 66.5 %, 24.5 %, 9.0 %.",
                 "Softmax bei Temperatur T = 1: 66,5 %, 24,5 %, 9,0 %.")
        self.play(FadeIn(bar), FadeIn(labs), FadeIn(tread), Write(form), run_time=1.2)
        self.wait(PACE * 1.0)
        self.cue("Divide the scores by T = 0.5: sharper. The top word gets 86.7 %.",
                 "Werte durch T = 0,5 teilen: spitzer. Das beste Wort bekommt 86,7 %.")
        self.play(t.animate.set_value(0.5), run_time=1.6)
        self.wait(PACE * 1.0)
        self.cue("T = 2: flatter. 50.6 %, 30.7 %, 18.6 %: the others get a real chance.",
                 "T = 2: flacher. 50,6 %, 30,7 %, 18,6 %: die anderen bekommen eine echte Chance.")
        self.play(t.animate.set_value(2.0), run_time=1.6)
        self.wait(PACE * 1.0)
        self.cue("T near 0 almost always picks the top word (like greedy decoding); a large T approaches equal chances.",
                 "T nahe 0 nimmt fast immer das beste Wort (wie greedy); ein großes T nähert sich gleichen Chancen.")
        self.play(t.animate.set_value(0.1), run_time=1.8)
        self.wait(PACE * 0.5)
        self.play(t.animate.set_value(5.0), run_time=2.2)
        self.wait(PACE * 0.6)
        self.cue("Low T: predictable text. High T: more surprising text, and at some point nonsense.",
                 "Niedriges T: vorhersehbarer Text. Hohes T: überraschenderer Text, irgendwann Unsinn.")
        note = Tex(T(r"low $T$: predictable \quad high $T$: surprising", r"niedriges $T$: vorhersehbar \quad hohes $T$: überraschend"),
                   font_size=30, color=MUTED).move_to(DOWN * 4.55)
        self.play(FadeIn(note))
        self.wait(PACE * 2.5)


# ---------------------------------------------------------------- self-attention
Q_IT = (1, 2)
KEYS = [(0, 0.5), (2, 1.5), (1, -0.5), (0.5, 1)]
RAW = [Q_IT[0] * k[0] + Q_IT[1] * k[1] for k in KEYS]
SCALED = [r / math.sqrt(2) for r in RAW]
_e = [math.exp(s) for s in SCALED]
WEIGHTS = [v / sum(_e) for v in _e]
assert RAW == [1, 5, 0, 2.5]
assert [round(s, 2) for s in SCALED] == [0.71, 3.54, 0, 1.77]
assert [round(100 * w, 1) for w in WEIGHTS] == [4.7, 79.4, 2.3, 13.6] and abs(sum(WEIGHTS) - 1) < 1e-12


class SelfAttention(Clip):
    slow = 1.45

    def construct(self):
        self.cue("The last token asks a question with its query q. Every token so far offers a key k.",
                 "Das letzte Token stellt mit seiner Query q eine Frage. Jedes bisherige Token bietet einen Key k an.")
        self.title("Self-attention: who does ``it'' listen to?", r"Self-Attention: auf wen hört \glqq er\grqq?")
        words = T(["the", "dog", "ran", "it"], ["der", "Hund", "lief", "er"])
        cols = [MUTED, EXP, LIN, HI]
        xs = [-2.7, -0.9, 0.9, 2.7]
        toks = VGroup(*[Tex(w, font_size=40, color=c).move_to(RIGHT * x + UP * 3.0) for w, x, c in zip(words, xs, cols)])
        keys = VGroup(*[MathTex("k = " + vec(*k, nd=1), font_size=26, color=MUTED).move_to(RIGHT * x + UP * 2.4) for k, x in zip(KEYS, xs)])
        q = MathTex("q = " + vec(*Q_IT), font_size=30, color=HI).next_to(toks[3], UP, buff=0.15)
        self.play(FadeIn(toks), run_time=0.7)
        self.play(FadeIn(keys), FadeIn(q), run_time=0.9)
        self.wait(PACE * 0.9)

        self.cue("Score = q · k, divided by √d (here d = 2): a high score means a good match.",
                 "Punktzahl = q · k, geteilt durch √d (hier d = 2): hoch heißt, es passt gut.")
        lab_s = MathTex(r"\tfrac{q\cdot k}{\sqrt{2}}", font_size=30, color=MUTED).move_to(LEFT * 3.55 + UP * 1.55)
        scores = VGroup(*[MathTex(num(s, 2), font_size=32).move_to(RIGHT * x + UP * 1.55) for s, x in zip(SCALED, xs)])
        self.play(FadeIn(lab_s), LaggedStart(*[FadeIn(s, shift=DOWN * 0.15) for s in scores], lag_ratio=0.15), run_time=1.0)
        self.wait(PACE * 1.0)

        self.cue("Softmax turns the scores into weights that add up to 1: dog gets 79 %.",
                 "Softmax macht aus den Punktzahlen Gewichte, die zusammen 1 ergeben: Hund bekommt 79 %.")
        base, H = DOWN * 1.2, 2.2
        bars = VGroup(*[Rectangle(width=1.1, height=max(w * H, 0.02), stroke_width=0, fill_color=c, fill_opacity=0.8)
                        .move_to(base + RIGHT * x, aligned_edge=DOWN) for w, x, c in zip(WEIGHTS, xs, cols)])
        pct = VGroup(*[MathTex(num(100 * w, 1) + r"\,\%", font_size=28).next_to(b, UP, buff=0.08) for w, b in zip(WEIGHTS, bars)])
        floor = Line(base + LEFT * 3.4, base + RIGHT * 3.4, color=MUTED, stroke_width=2)
        lab_w = Tex(T("weight", "Gewicht"), font_size=26, color=MUTED).next_to(floor, DOWN, buff=0.12).align_to(floor, LEFT)
        self.play(Create(floor), FadeIn(lab_w), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.15),
                  FadeIn(pct), run_time=1.2)
        self.wait(PACE * 1.0)

        self.cue("The token's new vector is the weighted sum of all values v: mostly dog, a little of the rest.",
                 "Der neue Vektor des Tokens ist die gewichtete Summe aller Values v: vor allem Hund, ein wenig vom Rest.")
        mix_lab = Tex(T("new vector for ``it'':", r"neuer Vektor für \glqq er\grqq:"), font_size=30).move_to(DOWN * 2.15)
        segs, x0, W = VGroup(), -3.2, 6.4
        for w, c in zip(WEIGHTS, cols):
            r = Rectangle(width=W * w, height=0.5, stroke_width=0, fill_color=c, fill_opacity=0.85)
            r.move_to(DOWN * 2.85 + RIGHT * (x0 + W * w / 2)); segs.add(r); x0 += W * w
        self.play(FadeOut(lab_s), FadeOut(scores), run_time=0.6)
        self.play(FadeIn(mix_lab), LaggedStart(*[GrowFromEdge(s, LEFT) for s in segs], lag_ratio=0.2), run_time=1.2)
        self.wait(PACE * 0.8)
        self.cue("All tokens do this at once, and the queries, keys and values are learned in training.",
                 "Alle Tokens machen das gleichzeitig, und Queries, Keys und Values werden im Training gelernt.")
        form = MathTex(r"\mathrm{Attention}(Q,K,V) = \mathrm{softmax}\!\left(\frac{QK^\top}{\sqrt{d}}\right)V", font_size=34).move_to(DOWN * 4.0)
        self.play(Write(form))
        self.wait(PACE * 2.5)


# ---------------------------------------------------------------- causal-mask
MASK_T = 4
_rows = []
for t in range(1, MASK_T + 1):
    z = [0.0 if j <= t else float("-inf") for j in range(1, MASK_T + 1)]
    e = [math.exp(v) for v in z]
    _rows.append([v / sum(e) for v in e])
assert all(abs(_rows[t - 1][j] - (1 / t if j < t else 0)) < 1e-12 for t in range(1, MASK_T + 1) for j in range(MASK_T))


class CausalMask(Clip):
    def construct(self):
        self.cue("Four positions. Row = the token that collects, column = the token it reads from.",
                 "Vier Positionen. Zeile = das Token, das sammelt, Spalte = das Token, von dem es liest.")
        self.title("The causal mask: no peeking ahead", "Die kausale Maske: nicht vorausschauen")
        c = 1.25
        origin = LEFT * 1.6 + UP * 2.2
        pos = lambda r, k: origin + RIGHT * c * k + DOWN * c * r
        cells = VGroup(*[Square(c, stroke_color=MUTED, stroke_width=2).move_to(pos(r, k)) for r in range(MASK_T) for k in range(MASK_T)])
        rl = VGroup(*[MathTex(str(r + 1), font_size=30, color=MUTED).next_to(pos(r, 0), LEFT, buff=c / 2 + 0.15) for r in range(MASK_T)])
        cl = VGroup(*[MathTex(str(k + 1), font_size=30, color=MUTED).next_to(pos(0, k), UP, buff=c / 2 + 0.12) for k in range(MASK_T)])
        rname = Tex(T("collects", "sammelt"), font_size=26, color=MUTED).rotate(PI / 2).next_to(rl, LEFT, buff=0.2)
        cname = Tex(T("reads from", "liest von"), font_size=26, color=MUTED).next_to(cl, UP, buff=0.12)
        self.play(Create(cells), FadeIn(rl), FadeIn(cl), FadeIn(rname), FadeIn(cname), run_time=1.2)
        zeros = VGroup(*[MathTex("0", font_size=34).move_to(pos(r, k)) for r in range(MASK_T) for k in range(MASK_T)])
        self.cue("Start with equal scores, all 0.", "Start mit gleichen Punktzahlen, alle 0.")
        self.play(FadeIn(zeros), run_time=0.7)
        self.wait(PACE * 0.7)
        self.cue("The future must stay hidden: every cell right of the diagonal gets −∞.",
                 "Die Zukunft muss verborgen bleiben: jede Zelle rechts der Diagonale bekommt −∞.")
        fut = [(r, k) for r in range(MASK_T) for k in range(MASK_T) if k > r]
        greys = VGroup(*[Square(c, stroke_width=0, fill_color=MUTED, fill_opacity=0.3).move_to(pos(r, k)) for r, k in fut])
        infs = VGroup(*[MathTex(r"-\infty", font_size=30, color=BAD).move_to(pos(r, k)) for r, k in fut])
        self.play(FadeIn(greys), *[ReplacementTransform(zeros[r * MASK_T + k], infs[i]) for i, (r, k) in enumerate(fut)], run_time=1.2)
        self.wait(PACE * 0.9)
        self.cue("Softmax per row: e^(−∞) = 0, so row t spreads its weight evenly over positions 1 to t.",
                 "Softmax pro Zeile: e^(−∞) = 0, also verteilt Zeile t ihr Gewicht gleichmäßig auf die Positionen 1 bis t.")
        fr = lambda t: "1" if t == 1 else rf"\frac{{1}}{{{t}}}"
        for r in range(MASK_T):
            new = [MathTex(fr(r + 1), font_size=36, color=HI).move_to(pos(r, k)) for k in range(r + 1)]
            newz = [MathTex("0", font_size=34, color=MUTED).move_to(pos(r, k)) for k in range(r + 1, MASK_T)]
            olds = [zeros[r * MASK_T + k] for k in range(r + 1)]
            oldi = [infs[fut.index((r, k))] for k in range(r + 1, MASK_T)]
            self.play(*[ReplacementTransform(o, n) for o, n in zip(olds, new)],
                      *[ReplacementTransform(o, n) for o, n in zip(oldi, newz)], run_time=0.8)
            self.wait(0.4)
        self.wait(PACE * 0.6)
        self.cue("Each position averages only its past. With query · key scores instead of 0, the weights become uneven: self-attention.",
                 "Jede Position mittelt nur ihre Vergangenheit. Mit Query · Key statt 0 werden die Gewichte ungleich: Self-Attention.")
        code = MathTex(r"\mathrm{softmax}(\text{" + T("scores", "Punktzahlen") + r"} + \text{" + T("mask", "Maske") + "})", font_size=36).move_to(DOWN * 3.5)
        note = Tex(T(r"row sums: $1$", r"Zeilensummen: $1$"), font_size=30, color=MUTED).move_to(DOWN * 4.3)
        self.play(FadeIn(code), FadeIn(note))
        self.wait(PACE * 2.5)
