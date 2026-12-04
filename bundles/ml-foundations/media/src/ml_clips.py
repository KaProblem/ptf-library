"""Short explainer videos for the ml-foundations bundle, made with Manim Community (MIT).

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


# ---------------------------------------------------------------- gradient-descent
L_gd = lambda w: (w - 3) ** 2
dL_gd = lambda w: 2 * (w - 3)


def descend(alpha, w0=0.0, n=8):
    ws = [w0]
    for _ in range(n):
        ws.append(ws[-1] - alpha * dL_gd(ws[-1]))
    return ws


W01 = descend(0.1, n=10)
assert abs(dL_gd(0) + 6) < 1e-12 and abs(W01[1] - 0.6) < 1e-12              # Key facts: α = 0.1, first step to 0.6
assert all(abs((3 - W01[k + 1]) - 0.8 * (3 - W01[k])) < 1e-12 for k in range(10))   # distance × 0.8 per step
assert [round(w, 2) for w in W01[:4]] == [0, 0.6, 1.08, 1.46] and round(L_gd(0.6), 2) == 5.76
assert L_gd(W01[10]) < 0.11   # nearly flat after 10 steps


class GradientStep(Clip):
    def construct(self):
        self.cue("The loss L(w) = (w − 3)². We start at w = 0 and do not know where the bottom is.",
                 "Der Verlust L(w) = (w − 3)². Wir starten bei w = 0 und kennen den Tiefpunkt nicht.")
        self.title("Gradient descent, step by step", "Gradientenabstieg, Schritt für Schritt")
        ax = axes([0, 6, 1], [0, 10, 2], xl=6.4, yl=3.8).move_to(UP * 1.55)
        names = axis_label(ax, "w", "L")
        curve = ax.plot(L_gd, x_range=[0, 6], color=EXP, stroke_width=5)
        self.play(Create(ax), FadeIn(names), Create(curve), run_time=1.2)

        w = ValueTracker(0.0)
        ball = always_redraw(lambda: Dot(ax.c2p(w.get_value(), L_gd(w.get_value())), color=LIN, radius=0.12))
        self.play(FadeIn(ball, scale=1.5))

        # the slope at w = 0 as a short tangent, then the step against it
        p0 = ax.c2p(0, 9)
        tan = Line(ax.c2p(-0.05, 9 + 0.3), ax.c2p(0.9, 9 - 5.4), color=MUTED, stroke_width=4)
        slope = MathTex(r"\tfrac{\partial L}{\partial w} = -6", font_size=32, color=MUTED).next_to(p0, RIGHT, buff=0.9).shift(UP * 0.1)
        self.cue("At w = 0 the slope is −6: the ground falls towards larger w.",
                 "Bei w = 0 ist die Steigung −6: der Boden fällt nach rechts ab.")
        self.play(Create(tan), FadeIn(slope), run_time=0.9)
        self.wait(PACE * 0.7)
        rule = MathTex(r"w \leftarrow w - \alpha\cdot\tfrac{\partial L}{\partial w}", font_size=38).move_to(DOWN * 0.95)
        step1 = MathTex(rf"0 - {num(0.1)}\cdot(-6) = {num(0.6)}", font_size=34, color=LIN).next_to(rule, DOWN, buff=0.2)
        self.cue("Step against the slope with learning rate α = 0.1: w = 0 − 0.1 · (−6) = 0.6.",
                 "Schritt gegen die Steigung mit Lernrate α = 0,1: w = 0 − 0,1 · (−6) = 0,6.")
        self.play(Write(rule), run_time=0.9)
        self.play(FadeIn(step1, shift=UP * 0.2), w.animate.set_value(W01[1]), run_time=1.2)
        self.play(FadeOut(tan), FadeOut(slope), run_time=0.4)
        self.wait(PACE * 0.8)

        # the loss curve: loss after each step
        lc = axes([0, 10, 2], [0, 10, 5], xl=6.0, yl=1.9).move_to(DOWN * 3.35)
        lnames = VGroup(Tex(T("step", "Schritt"), font_size=26, color=MUTED).next_to(lc.x_axis.get_right(), DOWN, buff=0.3),
                        MathTex("L", font_size=28, color=MUTED).next_to(lc.y_axis.get_top(), RIGHT, buff=0.15))
        self.cue("Repeat. Steep ground gives big steps, flat ground small ones.",
                 "Wiederholen. Wo es steil ist, wird der Schritt groß, wo es flach ist, klein.")
        self.play(FadeOut(step1), Create(lc), FadeIn(lnames), run_time=0.8)
        pts = [Dot(lc.c2p(0, L_gd(W01[0])), color=EXP, radius=0.06), Dot(lc.c2p(1, L_gd(W01[1])), color=EXP, radius=0.06)]
        self.play(FadeIn(pts[0]), FadeIn(pts[1]), run_time=0.4)
        trail = VGroup()
        for k in range(1, 10):
            trail.add(Dot(ax.c2p(W01[k], L_gd(W01[k])), color=LIN, radius=0.05, fill_opacity=0.5))
            d = Dot(lc.c2p(k + 1, L_gd(W01[k + 1])), color=EXP, radius=0.06)
            seg = Line(pts[-1].get_center(), d.get_center(), color=EXP, stroke_width=3)
            self.add(trail[-1])
            self.play(w.animate.set_value(W01[k + 1]), FadeIn(d), Create(seg), run_time=0.75 if k < 5 else 0.45)
            pts.append(d)
        self.cue("The loss per step drops fast, then flattens out: training has converged.",
                 "Der Verlust pro Schritt fällt erst schnell, dann flacht er ab: das Training ist konvergiert.")
        conv = Tex(T("flat = converged", "flach = konvergiert"), font_size=30, color=HI).move_to(lc.c2p(7.2, 6.2))
        self.play(FadeIn(conv), run_time=0.6)
        self.wait(PACE * 2.5)


W05, W1, W11 = descend(0.5, n=2), descend(1.0, n=4), descend(1.1, n=3)
assert W05[1] == 3                                                        # α = 0.5: one step onto 3
assert W1[:5] == [0, 6, 0, 6, 0]                                          # α = 1: bounces 0 → 6 → 0 → 6
assert [round(w, 2) for w in W11] == [0, 6.6, -1.32, 8.18]                # α = 1.1: further away each step
assert [round(L_gd(w), 1) for w in W11] == [9, 13.0, 18.7, 26.9]
assert all(abs(abs(1 - 2 * a) - f) < 1e-12 for a, f in [(0.1, 0.8), (0.5, 0), (1, 1), (1.1, 1.2)])


class LearningRateOvershoot(Clip):
    def construct(self):
        self.cue("Same loss L(w) = (w − 3)², same start w = 0, three bigger learning rates.",
                 "Gleicher Verlust L(w) = (w − 3)², gleicher Start w = 0, drei größere Lernraten.")
        self.title("When the step is too big", "Wenn der Schritt zu groß ist")
        lo, hi = 3 - math.sqrt(28), 3 + math.sqrt(28)
        ax = axes([-3, 9, 1], [0, 28, 5], xl=6.8, yl=4.4).move_to(UP * 1.2)
        names = axis_label(ax, "w", "L")
        curve = ax.plot(L_gd, x_range=[lo, hi], color=EXP, stroke_width=5)
        self.play(Create(ax), FadeIn(names), Create(curve), run_time=1.2)
        self.wait(PACE * 0.4)

        def run(ws, color, label, row, angle):
            dots = VGroup(*[Dot(ax.c2p(w, L_gd(w)), color=color, radius=0.1) for w in ws])
            self.play(FadeIn(dots[0], scale=1.4), run_time=0.3)
            jumps = VGroup()
            for a, b in zip(ws, ws[1:]):
                j = CurvedArrow(ax.c2p(a, L_gd(a)), ax.c2p(b, L_gd(b)), angle=angle if b > a else -angle,
                                color=color, stroke_width=4, tip_length=0.2)
                jumps.add(j)
                self.play(Create(j), FadeIn(dots[len(jumps)]), run_time=0.7)
            line = MathTex(*label, font_size=32, color=color).move_to(row)
            self.play(FadeIn(line, shift=UP * 0.2), run_time=0.5)
            return VGroup(dots, jumps), line

        def fade_run(g):
            """Dim a finished run: dots and arrow strokes, but keep the arcs unfilled."""
            anims = [g[0].animate.set_opacity(0.3)]
            for j in g[1]:
                tgt = j.copy().set_stroke(opacity=0.3)
                tgt.tip.set_fill(opacity=0.3)
                anims.append(Transform(j, tgt))
            return anims

        rows = [DOWN * 1.75, DOWN * 2.5, DOWN * 3.25]
        self.cue("α = 0.5: one step lands exactly on the minimum.",
                 "α = 0,5: ein Schritt landet genau im Minimum.")
        g, _ = run(W05[:2], HI, [rf"\alpha={num(0.5)}:", r"\;0\to 3", r"\quad\text{" + T("done in one step", "fertig in einem Schritt") + "}"], rows[0], -PI / 3)
        self.wait(PACE * 0.6)
        self.play(*fade_run(g), run_time=0.4)
        self.cue("α = 1: 0 → 6 → 0 → 6. It jumps over the valley and bounces forever.",
                 "α = 1: 0 → 6 → 0 → 6. Es springt über das Tal und pendelt ewig.")
        g, _ = run(W1[:4], LIN, [r"\alpha=1:", r"\;0\to 6\to 0\to 6", r"\quad\text{" + T("bounces", "pendelt") + "}"], rows[1], -PI / 4)
        self.wait(PACE * 0.6)
        self.play(*fade_run(g), run_time=0.4)
        self.cue("α = 1.1: 0 → 6.6 → −1.32 → 8.18. Every jump lands higher: training blows up.",
                 "α = 1,1: 0 → 6,6 → −1,32 → 8,18. Jeder Sprung landet höher: das Training explodiert.")
        run(W11, BAD, [rf"\alpha={num(1.1)}:", rf"\;0\to {num(6.6)}\to {num(-1.32, 2)}\to {num(8.18, 2)}",
                       r"\quad\text{" + T("diverges", "divergiert") + "}"], rows[2], -PI / 5)
        self.wait(PACE * 0.6)
        self.cue("Here the distance to 3 is multiplied by |1 − 2α| per step: below 1 it shrinks, above 1 it grows.",
                 "Hier wird der Abstand zu 3 pro Schritt mit |1 − 2α| multipliziert: unter 1 schrumpft er, über 1 wächst er.")
        rule = MathTex(r"|w-3| \;\to\; |1-2\alpha|\cdot|w-3|", font_size=36).move_to(DOWN * 4.25)
        self.play(Write(rule))
        self.wait(PACE * 2.5)


# ---------------------------------------------------------------- linear-regression
LABELS, PREDS = [12, 20, 15, 30], [10, 22, 15, 24]
ERR = [y - p for y, p in zip(LABELS, PREDS)]
assert ERR == [2, -2, 0, 6]
assert sum(abs(e) for e in ERR) == 10 and sum(e * e for e in ERR) == 44
assert sum(abs(e) for e in ERR) / 4 == 2.5 and sum(e * e for e in ERR) / 4 == 11
assert round(36 / 44 * 100) == 82 and round(6 / 10 * 100) == 60


class LossSquares(Clip):
    def construct(self):
        self.cue("Four examples: the labels 12, 20, 15, 30 and the model's predictions 10, 22, 15, 24.",
                 "Vier Beispiele: die Labels 12, 20, 15, 30 und die Vorhersagen des Modells 10, 22, 15, 24.")
        self.title("Why squared errors punish outliers", r"Warum Quadrieren Ausreißer bestraft")
        ax = axes([0, 5, 1], [0, 32, 10], xl=6.2, yl=4.6).move_to(UP * 1.25)
        ax.x_axis.numbers.set_opacity(0)
        unit = ax.c2p(0, 1)[1] - ax.c2p(0, 0)[1]
        legend = VGroup(Dot(color=INK, radius=0.08), Tex(T("label", "Label"), font_size=28),
                        Circle(radius=0.08, color=LIN, stroke_width=4), Tex(T("prediction", "Vorhersage"), font_size=28, color=LIN)
                        ).arrange(RIGHT, buff=0.15).next_to(ax, UP, buff=0.05).align_to(ax, LEFT).shift(RIGHT * 0.4)
        legend[2].shift(RIGHT * 0.3); legend[3].shift(RIGHT * 0.3)
        self.play(Create(ax), FadeIn(legend), run_time=1.0)
        ys = VGroup(*[Dot(ax.c2p(i + 1, y), color=INK, radius=0.09) for i, y in enumerate(LABELS)])
        ps = VGroup(*[Circle(radius=0.09, color=LIN, stroke_width=4).move_to(ax.c2p(i + 1, p)) for i, p in enumerate(PREDS)])
        self.play(LaggedStart(*[FadeIn(d) for d in ys], lag_ratio=0.2), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(c) for c in ps], lag_ratio=0.2), run_time=0.8)
        self.wait(PACE * 0.6)

        self.cue("The errors are 2, −2, 0 and 6. As distances they add up to L1 = 10.",
                 "Die Fehler sind 2, −2, 0 und 6. Als Abstände ergeben sie L1 = 10.")
        segs = VGroup(*[Line(ax.c2p(i + 1, p), ax.c2p(i + 1, y), color=EXP, stroke_width=5)
                        for i, (y, p) in enumerate(zip(LABELS, PREDS)) if y != p])
        elabs = VGroup(*[MathTex(str(abs(e)), font_size=28, color=EXP).next_to(ax.c2p(i + 1, (LABELS[i] + PREDS[i]) / 2), LEFT, buff=0.15)
                         for i, e in enumerate(ERR) if e])
        self.play(Create(segs), FadeIn(elabs), run_time=1.0)
        bar_w = 6.4

        def share_bar(parts, total, y, color, tex):
            """A bar of full width split into the shares of each example; the largest share highlighted."""
            rects, x = VGroup(), -bar_w / 2
            for k, v in enumerate(parts):
                w = bar_w * v / total
                if w <= 0:
                    continue
                r = Rectangle(width=w, height=0.42, stroke_color=WHITE, stroke_width=2,
                              fill_color=BAD if v == max(parts) else color, fill_opacity=0.75)
                r.move_to(np.array([x + w / 2, y, 0])); rects.add(r); x += w
            lab = MathTex(*tex, font_size=32).next_to(rects, UP, buff=0.12).align_to(rects, LEFT)
            return rects, lab

        r1, l1 = share_bar([abs(e) for e in ERR], 10, -2.0, LIN,
                           [r"L_1 = 2+2+0+6 = 10", rf"\quad \text{{{T('the 6:', 'die 6:')}}}\ 60\,\%"])
        l1[1].set_color(BAD)
        self.play(FadeIn(l1), LaggedStart(*[GrowFromEdge(r, LEFT) for r in r1], lag_ratio=0.3), run_time=1.0)
        self.wait(PACE * 0.9)

        self.cue("Squared, each error becomes a square: 4, 4, 0 and 36. L2 = 44.",
                 "Quadriert wird jeder Fehler zu einem Quadrat: 4, 4, 0 und 36. L2 = 44.")
        sqs = VGroup()
        for i, (y, p) in enumerate(zip(LABELS, PREDS)):
            if y == p:
                continue
            side = abs(y - p) * unit
            s = Square(side_length=side, color=EXP, fill_color=EXP, fill_opacity=0.25, stroke_width=3)
            s.move_to(ax.c2p(i + 1, (y + p) / 2)).shift(RIGHT * side / 2)
            sqs.add(s)
        self.play(LaggedStart(*[DrawBorderThenFill(s) for s in sqs], lag_ratio=0.3), run_time=1.4)
        r2, l2 = share_bar([e * e for e in ERR], 44, -3.55, LIN,
                           [r"L_2 = 4+4+0+36 = 44", rf"\quad \text{{{T('the 36:', 'die 36:')}}}\ 82\,\%"])
        l2[1].set_color(BAD)
        self.play(FadeIn(l2), LaggedStart(*[GrowFromEdge(r, LEFT) for r in r2], lag_ratio=0.3), run_time=1.0)
        self.wait(PACE * 0.9)
        self.cue("The one big error makes up 60 % of L1 but 82 % of L2: squaring lets large errors dominate.",
                 "Der eine große Fehler macht 60 % von L1 aus, aber 82 % von L2: Quadrieren lässt große Fehler dominieren.")
        mse = MathTex(r"\text{MAE} = 10/4 = " + num(2.5), r"\qquad", r"\text{MSE} = 44/4 = 11", font_size=32, color=MUTED).move_to(DOWN * 4.45)
        self.play(FadeIn(mse))
        self.wait(PACE * 2.5)


# ---------------------------------------------------------------- logistic-regression
sig = lambda z: 1 / (1 + math.exp(-z))
z_spam = lambda x: -2 + 0.8 * x
assert sig(0) == 0.5 and round(sig(2), 2) == 0.88 and round(sig(-2), 2) == 0.12
assert [round(sig(z_spam(x)), 2) for x in range(6)] == [0.12, 0.23, 0.4, 0.6, 0.77, 0.88]
assert abs(z_spam(5) - 2) < 1e-12 and abs(z_spam(2.5)) < 1e-12
assert 0.99 < sig(6) < 1 and 0 < sig(-6) < 0.01


class SigmoidSquash(Clip):
    def construct(self):
        self.cue("A spam filter computes a score z = −2 + 0.8x, where x counts suspicious words.",
                 "Ein Spamfilter berechnet den Wert z = −2 + 0,8x; x zählt verdächtige Wörter.")
        self.title("From score to probability", "Vom Wert zur Wahrscheinlichkeit")
        ax = axes([-6, 6, 2], [0, 1, 0.5], xl=6.6, yl=4.2, nd=1).move_to(UP * 1.3)
        ax.y_axis.numbers.set_opacity(0)
        plabs = VGroup(MathTex(num(0.5), font_size=26, color=MUTED).next_to(ax.c2p(-6, 0.5), UP, buff=0.08).shift(RIGHT * 0.25),
                       MathTex("1", font_size=26, color=MUTED).next_to(ax.c2p(-6, 1), UP, buff=0.08).shift(RIGHT * 0.1))
        names = axis_label(ax, "z", "p")
        curve = ax.plot(sig, x_range=[-6, 6], color=EXP, stroke_width=5)
        half = DashedLine(ax.c2p(-6, 0.5), ax.c2p(6, 0.5), color=MUTED, stroke_width=2, dash_length=0.1)
        top = DashedLine(ax.c2p(-6, 1), ax.c2p(6, 1), color=MUTED, stroke_width=2, dash_length=0.1)
        form = MathTex(r"\sigma(z) = \frac{1}{1+e^{-z}}", font_size=36, color=EXP).move_to(ax.c2p(-3.4, 0.78))
        self.play(Create(ax), FadeIn(names), run_time=0.9)
        self.cue("The sigmoid bends every score into a probability between 0 and 1.",
                 "Die Sigmoidfunktion biegt jeden Wert zu einer Wahrscheinlichkeit zwischen 0 und 1.")
        self.play(Create(curve), FadeIn(form), Create(half), Create(top), FadeIn(plabs), run_time=1.4)
        self.wait(PACE * 0.6)

        x = ValueTracker(0)
        zx = lambda: z_spam(x.get_value())
        zdot = always_redraw(lambda: Dot(ax.c2p(zx(), 0), color=LIN, radius=0.09))
        up = always_redraw(lambda: DashedLine(ax.c2p(zx(), 0), ax.c2p(zx(), sig(zx())), color=LIN, stroke_width=3, dash_length=0.08))
        over = always_redraw(lambda: DashedLine(ax.c2p(zx(), sig(zx())), ax.c2p(-6, sig(zx())), color=HI, stroke_width=3, dash_length=0.08))
        pdot = always_redraw(lambda: Dot(ax.c2p(zx(), sig(zx())), color=HI, radius=0.1))
        readout = always_redraw(lambda: MathTex(
            rf"x = {round(x.get_value())}", r"\quad", rf"z = {num(zx(), 1)}", r"\quad", rf"p = {num(sig(zx()), 2)}",
            font_size=38).set_color_by_tex("x =", INK).move_to(DOWN * 1.7))
        self.cue("No suspicious words: z = −2, so p ≈ 0.12.",
                 "Keine verdächtigen Wörter: z = −2, also p ≈ 0,12.")
        self.play(FadeIn(zdot), Create(up), Create(over), FadeIn(pdot), FadeIn(readout), run_time=0.9)
        self.wait(PACE * 0.8)
        self.cue("Each extra word raises z by 0.8. At five words z = 2 and p ≈ 0.88.",
                 "Jedes weitere Wort hebt z um 0,8. Bei fünf Wörtern ist z = 2 und p ≈ 0,88.")
        for k in range(1, 6):
            self.play(x.animate.set_value(k), run_time=0.7, rate_func=smooth)
            self.wait(0.35)
        self.wait(PACE * 0.4)
        self.cue("Far out, p comes close to 0 or 1 but never reaches it: a probability, not a certainty.",
                 "Weit draußen kommt p nahe an 0 oder 1, erreicht es aber nie: eine Wahrscheinlichkeit, keine Gewissheit.")
        ends = MathTex(rf"\sigma(-6) \approx {num(sig(-6), 3)}", r"\qquad", rf"\sigma(6) \approx {num(sig(6), 3)}",
                       font_size=34, color=MUTED).move_to(DOWN * 2.8)
        self.play(FadeIn(ends))
        rule = MathTex(r"p > 0{,}5 \iff z > 0" if DE else r"p > 0.5 \iff z > 0", font_size=34, color=MUTED).move_to(DOWN * 3.7)
        self.play(FadeIn(rule))
        self.wait(PACE * 2.5)


# ---------------------------------------------------------------- neural-networks
relu = lambda v: max(0.0, v)
bump = lambda x: relu(x) - 2 * relu(x - 1) + relu(x - 2)
assert [bump(x) for x in [-1, 0, 0.5, 1, 1.5, 2, 3]] == [0, 0, 0.5, 1, 0.5, 0, 0]
target = lambda x: x * (4 - x) / 2


def approx(width):
    """Piecewise-linear interpolation of target at a spacing of width, built only from scaled, shifted bumps."""
    knots = [i * width for i in range(1, round(4 / width))]
    return lambda x: sum(target(c) * bump((x - c) / width + 1) for c in knots), len(knots)


f1, n1 = approx(1.0)
f2, n2 = approx(0.5)
assert (n1, n2) == (3, 7) and [f1(x) for x in [1, 2, 3]] == [1.5, 2, 1.5]
err = lambda f: max(abs(f(i / 100) - target(i / 100)) for i in range(401))
assert abs(err(f1) - 0.125) < 1e-9 and abs(err(f2) - 0.03125) < 1e-9  # 4 × smaller with half the spacing


class ReluBump(Clip):
    slow = 1.3

    def construct(self):
        self.cue("ReLU(x) = max(0, x) is a straight line with one bend.",
                 "ReLU(x) = max(0, x) ist eine Gerade mit einem Knick.")
        self.title("Curves from ReLU pieces", "Kurven aus ReLU-Stücken")
        ax = axes([-0.5, 3, 1], [-2, 3, 1], xl=6.2, yl=3.6).move_to(UP * 2.0)
        self.play(Create(ax), run_time=0.8)
        pieces = [(lambda x: relu(x), LIN, r"\mathrm{ReLU}(x)"),
                  (lambda x: -2 * relu(x - 1), EXP, r"-2\,\mathrm{ReLU}(x-1)"),
                  (lambda x: relu(x - 2), HI, r"\mathrm{ReLU}(x-2)")]
        graphs, labels = VGroup(), VGroup()
        for k, (f, c, tex) in enumerate(pieces):
            # plot only where the piece stays inside the axes
            hi = 3 if k != 1 else 2.0
            graphs.add(ax.plot(f, x_range=[-0.5, hi], color=c, stroke_width=4, use_smoothing=False, discontinuities=[0, 1, 2]))
            labels.add(MathTex(tex, font_size=30, color=c))
        labels.arrange(DOWN, aligned_edge=LEFT, buff=0.12).next_to(ax, DOWN, buff=0.3).align_to(ax, LEFT).shift(RIGHT * 0.5)
        self.play(Create(graphs[0]), FadeIn(labels[0]), run_time=0.9)
        self.wait(PACE * 0.5)
        self.cue("Shift it, scale it, add three of them: up from 0, down from 1, flat again from 2.",
                 "Verschieben, strecken, drei davon addieren: ab 0 hinauf, ab 1 hinunter, ab 2 wieder flach.")
        self.play(Create(graphs[1]), FadeIn(labels[1]), run_time=0.9)
        self.play(Create(graphs[2]), FadeIn(labels[2]), run_time=0.9)
        self.wait(PACE * 0.6)
        b = ax.plot(bump, x_range=[-0.5, 3], color=INK, stroke_width=6, use_smoothing=False, discontinuities=[0, 1, 2])
        self.cue("The sum is a bump: 0, up to 1 at x = 1, back to 0 at x = 2.",
                 "Die Summe ist ein Hügel: 0, bei x = 1 hinauf auf 1, bei x = 2 zurück auf 0.")
        self.play(graphs.animate.set_stroke(opacity=0.3), labels.animate.set_opacity(0.4), Create(b), run_time=1.2)
        self.wait(PACE * 1.0)

        bx = axes([0, 4, 1], [0, 2, 1], xl=6.2, yl=2.4).move_to(DOWN * 2.85)
        tgt = bx.plot(target, x_range=[0, 4], color=MUTED, stroke_width=8, stroke_opacity=0.35)
        a1 = bx.plot(f1, x_range=[0, 4], color=LIN, stroke_width=4, use_smoothing=False, discontinuities=[1, 2, 3])
        a2 = bx.plot(f2, x_range=[0, 4], color=HI, stroke_width=4, use_smoothing=False,
                     discontinuities=[i / 2 for i in range(1, 8)])
        cap = always_redraw(lambda: VGroup())
        self.cue("A hidden layer adds many such bumps. Three of them already trace a curve roughly.",
                 "Eine versteckte Schicht addiert viele solche Hügel. Drei davon zeichnen eine Kurve schon grob nach.")
        self.play(FadeOut(labels), Create(bx), Create(tgt), run_time=0.9)
        l1 = Tex(T("3 bumps", "3 Hügel"), font_size=28, color=LIN).move_to(bx.c2p(3.6, 1.9))
        self.play(Create(a1), FadeIn(l1), run_time=1.1)
        self.wait(PACE * 0.7)
        self.cue("Seven narrower bumps fit four times closer. More units, more capacity.",
                 "Sieben schmalere Hügel passen viermal genauer. Mehr Neuronen, mehr Kapazität.")
        l2 = Tex(T("7 bumps", "7 Hügel"), font_size=28, color=HI).move_to(bx.c2p(3.6, 1.9))
        self.play(ReplacementTransform(a1, a2), ReplacementTransform(l1, l2), run_time=1.2)
        self.wait(PACE * 2.5)


# ---------------------------------------------------------------- backpropagation
X, W1_, W2_, Y = 2, 1.5, -2, 0
h = relu(W1_ * X); yp = W2_ * h; L = (yp - Y) ** 2
dyp = 2 * (yp - Y); dw2 = dyp * h; dh = dyp * W2_; dw1 = dh * (1 if W1_ * X > 0 else 0) * X
assert (h, yp, L) == (3, -6, 36) and (dyp, dw2, dh, dw1) == (-12, -36, 24, 48)
ALPHA = 0.01
nw1, nw2 = W1_ - ALPHA * dw1, W2_ - ALPHA * dw2
nh = relu(nw1 * X); nyp = nw2 * nh; nL = (nyp - Y) ** 2
assert (round(nw1, 2), round(nw2, 2), round(nyp, 2), round(nL, 1)) == (1.02, -1.64, -3.35, 11.2)


class BackpropChain(Clip):
    slow = 1.4

    def construct(self):
        self.cue("A tiny network: x → h = ReLU(w₁x) → y′ = w₂h, with loss (y′ − y)² and target y = 0.",
                 "Ein winziges Netz: x → h = ReLU(w₁x) → y′ = w₂h, Verlust (y′ − y)², Ziel y = 0.")
        self.title("Backpropagation: the error flows back", r"Backpropagation: der Fehler läuft zurück")
        xs = [-3.0, -1.0, 1.0, 3.0]
        Y0 = 2.6
        nodes = VGroup(*[Circle(radius=0.42, color=INK, stroke_width=3).move_to(RIGHT * x + UP * Y0) for x in xs])
        nnames = VGroup(*[MathTex(s, font_size=34).move_to(n) for s, n in zip(["x", "h", "y'", "L"], nodes)])
        edges = VGroup(*[Arrow(nodes[i].get_right(), nodes[i + 1].get_left(), buff=0.05, color=MUTED, stroke_width=4,
                               max_tip_length_to_length_ratio=0.2) for i in range(3)])
        elabs = VGroup(MathTex(rf"w_1 = {num(W1_)}", font_size=28, color=MUTED),
                       MathTex(r"w_2 = -2", font_size=28, color=MUTED),
                       MathTex(r"(y'-0)^2", font_size=28, color=MUTED))
        for l, e in zip(elabs, edges):
            l.next_to(e, UP, buff=0.55)
        self.play(Create(nodes), FadeIn(nnames), run_time=0.9)
        self.play(LaggedStart(*[GrowArrow(e) for e in edges], lag_ratio=0.25), FadeIn(elabs), run_time=1.0)
        self.wait(PACE * 0.6)

        fwd = Tex(T("forward", "vorwärts"), font_size=28, color=LIN).move_to(UP * 3.85 + LEFT * 2.9)
        vals = VGroup(*[MathTex(s, font_size=34, color=LIN).next_to(n, UP, buff=0.12)
                        for s, n in zip(["2", "3", "-6", "36"], nodes)])
        for l in elabs:
            l.shift(UP * 0.0)
        self.cue("Forward: x = 2, h = ReLU(1.5 · 2) = 3, y′ = −2 · 3 = −6, loss 36.",
                 "Vorwärts: x = 2, h = ReLU(1,5 · 2) = 3, y′ = −2 · 3 = −6, Verlust 36.")
        self.play(FadeIn(fwd), FadeIn(vals[0]), run_time=0.5)
        for i in range(3):
            pulse = Dot(nodes[i].get_right(), color=LIN, radius=0.08)
            self.play(MoveAlongPath(pulse, Line(nodes[i].get_right(), nodes[i + 1].get_left())), run_time=0.6)
            self.remove(pulse)
            self.play(FadeIn(vals[i + 1], scale=1.3), run_time=0.4)
        self.wait(PACE * 0.7)

        bwd = Tex(T("backward", "rückwärts"), font_size=28, color=EXP).move_to(UP * 1.35 + LEFT * 2.9)
        grads = VGroup(MathTex(r"\tfrac{\partial L}{\partial y'} = -12", font_size=30, color=EXP).move_to(RIGHT * 2.2 + UP * 1.35),
                       MathTex(r"\tfrac{\partial L}{\partial h} = 24", font_size=30, color=EXP).move_to(LEFT * 0.4 + UP * 1.35))
        self.cue("Backward: the loss pulls on y′ with 2 · (−6 − 0) = −12.",
                 "Rückwärts: der Verlust zieht an y′ mit 2 · (−6 − 0) = −12.")
        back = [Arrow(nodes[3].get_bottom() + DOWN * 0.15, nodes[2].get_bottom() + DOWN * 0.15, color=EXP, stroke_width=4, buff=0,
                      path_arc=-PI / 3, max_tip_length_to_length_ratio=0.12),
                Arrow(nodes[2].get_bottom() + DOWN * 0.15, nodes[1].get_bottom() + DOWN * 0.15, color=EXP, stroke_width=4, buff=0,
                      path_arc=-PI / 3, max_tip_length_to_length_ratio=0.12),
                Arrow(nodes[1].get_bottom() + DOWN * 0.15, nodes[0].get_bottom() + DOWN * 0.15, color=EXP, stroke_width=4, buff=0,
                      path_arc=-PI / 3, max_tip_length_to_length_ratio=0.12)]
        self.play(FadeIn(bwd), Create(back[0]), run_time=0.8)
        g1 = grads[0].next_to(back[0], DOWN, buff=0.1)
        self.play(FadeIn(g1), run_time=0.5)
        self.wait(PACE * 0.6)

        rows = [DOWN * 0.15, DOWN * 0.9]
        self.cue("Each step back multiplies by a local factor: w₂ gets −12 · 3 = −36, h gets −12 · (−2) = 24.",
                 "Jeder Schritt zurück multipliziert mit einem lokalen Faktor: w₂ bekommt −12 · 3 = −36, h bekommt −12 · (−2) = 24.")
        gw2 = MathTex(r"\tfrac{\partial L}{\partial w_2} = -12\cdot 3 = -36", font_size=32, color=EXP).move_to(rows[0])
        self.play(Create(back[1]), run_time=0.7)
        g2 = grads[1].next_to(back[1], DOWN, buff=0.1)
        self.play(FadeIn(g2), FadeIn(gw2, shift=UP * 0.2), run_time=0.6)
        self.wait(PACE * 0.8)
        self.cue("ReLU lets the signal through, so w₁ gets 24 · 1 · 2 = 48.",
                 "ReLU lässt das Signal durch, also bekommt w₁ 24 · 1 · 2 = 48.")
        gw1 = MathTex(r"\tfrac{\partial L}{\partial w_1} = 24\cdot 1\cdot 2 = 48", font_size=32, color=EXP).move_to(rows[1])
        self.play(Create(back[2]), FadeIn(gw1, shift=UP * 0.2), run_time=0.9)
        self.wait(PACE * 0.9)

        self.cue("One gradient step with α = 0.01: w₁ = 1.02, w₂ = −1.64. The loss drops from 36 to 11.2.",
                 "Ein Gradientenschritt mit α = 0,01: w₁ = 1,02, w₂ = −1,64. Der Verlust fällt von 36 auf 11,2.")
        up1 = MathTex(rf"w_1 = {num(1.5)} - {num(0.01, 2)}\cdot 48 = {num(nw1, 2)}", font_size=32, color=HI).move_to(DOWN * 2.0)
        up2 = MathTex(rf"w_2 = -2 - {num(0.01, 2)}\cdot(-36) = {num(nw2, 2)}", font_size=32, color=HI).move_to(DOWN * 2.75)
        self.play(FadeIn(up1, shift=UP * 0.2), run_time=0.6)
        self.play(FadeIn(up2, shift=UP * 0.2), run_time=0.6)
        loss = MathTex(rf"L:\ 36 \;\to\; {num(nL, 1)}", font_size=40, color=HI).move_to(DOWN * 3.85)
        self.play(Write(loss), run_time=0.9)
        self.wait(PACE * 2.5)


# ---------------------------------------------------------------- overfitting-regularization
VAL = [0.90, 0.60, 0.45, 0.41, 0.43, 0.48]     # Key facts
TRAIN = [0.85, 0.52, 0.36, 0.28, 0.22, 0.17]   # an illustrative training curve that keeps falling
best = min(range(6), key=lambda i: VAL[i]) + 1
assert best == 4 and VAL[best - 1] == 0.41
assert all(a > b for a, b in zip(TRAIN, TRAIN[1:])) and all(t < v for t, v in zip(TRAIN, VAL))
gaps = [round(v - t, 2) for t, v in zip(TRAIN, VAL)]
assert all(a < b for a, b in zip(gaps[2:], gaps[3:]))   # the gap grows once overfitting starts


class EarlyStopping(Clip):
    def construct(self):
        self.cue("We train for six epochs and after each one measure the loss on training and on validation data.",
                 "Wir trainieren sechs Epochen und messen nach jeder den Verlust auf Trainings- und Validierungsdaten.")
        self.title("When to stop training", "Wann man das Training stoppt")
        ax = axes([0, 6.5, 1], [0, 1, 0.2], xl=6.4, yl=4.8, nd=1).move_to(UP * 1.1)
        names = VGroup(Tex(T("epoch", "Epoche"), font_size=26, color=MUTED).next_to(ax.x_axis.get_right(), DOWN, buff=0.35),
                       Tex(T("loss", "Verlust"), font_size=26, color=MUTED).next_to(ax.y_axis.get_top(), RIGHT, buff=0.15))
        leg = VGroup(Line(ORIGIN, RIGHT * 0.5, color=LIN, stroke_width=5), Tex(T("training", "Training"), font_size=28, color=LIN),
                     Line(ORIGIN, RIGHT * 0.5, color=EXP, stroke_width=5), Tex(T("validation", "Validierung"), font_size=28, color=EXP)
                     ).arrange(RIGHT, buff=0.15)
        leg[2].shift(RIGHT * 0.35); leg[3].shift(RIGHT * 0.35)
        leg.next_to(ax, DOWN, buff=0.75)
        self.play(Create(ax), FadeIn(names), FadeIn(leg), run_time=1.0)
        tdots = [Dot(ax.c2p(i + 1, v), color=LIN, radius=0.07) for i, v in enumerate(TRAIN)]
        vdots = [Dot(ax.c2p(i + 1, v), color=EXP, radius=0.07) for i, v in enumerate(VAL)]
        readout = always_redraw(lambda: VGroup())
        self.cue("At first both fall: the model learns patterns that hold for new data too.",
                 "Zuerst fallen beide: das Modell lernt Muster, die auch für neue Daten gelten.")
        self.play(FadeIn(tdots[0]), FadeIn(vdots[0]), run_time=0.4)
        for i in range(1, 4):
            self.play(Create(Line(tdots[i - 1].get_center(), tdots[i].get_center(), color=LIN, stroke_width=4)),
                      Create(Line(vdots[i - 1].get_center(), vdots[i].get_center(), color=EXP, stroke_width=4)),
                      FadeIn(tdots[i]), FadeIn(vdots[i]), run_time=0.8)
        self.wait(PACE * 0.6)
        self.cue("After epoch 4 the training loss keeps falling, but validation rises: 0.41, 0.43, 0.48. Overfitting.",
                 "Nach Epoche 4 fällt der Trainingsverlust weiter, die Validierung steigt: 0,41, 0,43, 0,48. Überanpassung.")
        for i in range(4, 6):
            self.play(Create(Line(tdots[i - 1].get_center(), tdots[i].get_center(), color=LIN, stroke_width=4)),
                      Create(Line(vdots[i - 1].get_center(), vdots[i].get_center(), color=BAD, stroke_width=4)),
                      FadeIn(tdots[i]), FadeIn(vdots[i]), run_time=0.9)
        gap = Polygon(*[ax.c2p(i + 1, VAL[i]) for i in range(3, 6)], *[ax.c2p(i + 1, TRAIN[i]) for i in range(5, 2, -1)],
                      stroke_width=0, fill_color=BAD, fill_opacity=0.15)
        gl = Tex(T("gap grows", "Lücke wächst"), font_size=28, color=BAD).move_to(ax.c2p(5.5, 0.62))
        self.play(FadeIn(gap), FadeIn(gl), run_time=0.8)
        self.wait(PACE * 0.9)
        self.cue("Early stopping keeps the model from epoch 4, where validation loss was lowest (0.41).",
                 "Early Stopping behält das Modell aus Epoche 4, wo der Validierungsverlust am kleinsten war (0,41).")
        mark = DashedLine(ax.c2p(best, 0), ax.c2p(best, 0.95), color=HI, stroke_width=3, dash_length=0.1)
        ring = Circle(radius=0.16, color=HI, stroke_width=4).move_to(vdots[best - 1])
        bl = Tex(T(r"best: epoch 4", r"am besten: Epoche 4"), font_size=30, color=HI).next_to(ax.c2p(best, 0.95), UP, buff=0.08)
        self.play(Create(mark), Create(ring), FadeIn(bl), run_time=0.9)
        keep = VGroup(*[Tex(line, font_size=30, color=HI) for line in
                        T([r"keep this model:", r"stop when validation stops improving"],
                          [r"dieses Modell behalten:", r"stoppen, sobald die Validierung nicht mehr besser wird"])]
                      ).arrange(DOWN, buff=0.12).move_to(DOWN * 4.2)
        self.play(FadeIn(keep))
        self.wait(PACE * 2.5)


# ---------------------------------------------------------------- roc-auc
EMAILS = [(0.95, 1), (0.85, 1), (0.70, 0), (0.60, 1), (0.45, 0), (0.40, 1), (0.20, 0), (0.10, 0)]
POS = sum(y for _, y in EMAILS); NEG = len(EMAILS) - POS


def rates(t):
    tp = sum(1 for s, y in EMAILS if s >= t and y); fp = sum(1 for s, y in EMAILS if s >= t and not y)
    return fp / NEG, tp / POS


assert (POS, NEG) == (4, 4)
assert rates(0.8) == (0, 0.5) and rates(0.5) == (0.25, 0.75) and rates(0.3) == (0.5, 1)
ROC = [(0.0, 0.0)] + [rates(s) for s, _ in EMAILS]
pairs = sum(1 for sp, yp in EMAILS if yp for sn, yn in EMAILS if not yn and sp > sn)
auc = sum((ROC[i + 1][0] - ROC[i][0]) * ROC[i + 1][1] for i in range(len(ROC) - 1))
assert pairs == 13 and auc == 13 / 16 and round(auc, 2) == 0.81


class RocSweep(Clip):
    slow = 1.3

    def construct(self):
        self.cue("Eight emails with their spam scores. Filled = spam, open = normal.",
                 "Acht E-Mails mit ihrem Spam-Wert. Gefüllt = Spam, leer = normal.")
        self.title("Sweeping the threshold: the ROC curve", "Die Schwelle wandert: die ROC-Kurve")
        line = NumberLine(x_range=[0, 1, 0.1], length=6.6, color=MUTED, include_numbers=True, font_size=24,
                          decimal_number_config=dict(color=MUTED, num_decimal_places=1)).move_to(UP * 2.6)
        for k, n in enumerate(line.numbers):
            if k % 2:
                n.set_opacity(0)
        mails = VGroup()
        for s, y in EMAILS:
            d = Dot(line.n2p(s) + UP * 0.45, radius=0.13, color=EXP) if y else \
                Circle(radius=0.12, color=LIN, stroke_width=4).move_to(line.n2p(s) + UP * 0.45)
            mails.add(d)
        self.play(Create(line), LaggedStart(*[FadeIn(m, shift=DOWN * 0.2) for m in mails], lag_ratio=0.1), run_time=1.4)
        self.wait(PACE * 0.4)

        ax = axes([0, 1, 0.25], [0, 1, 0.25], xl=4.2, yl=4.2, nd=2, xnd=2).move_to(DOWN * 1.55 + RIGHT * 0.3)
        names = VGroup(Tex(T("false positive rate", "Falsch-positiv-Rate"), font_size=26, color=MUTED).next_to(ax.x_axis, DOWN, buff=0.5),
                       Tex(T("true positive rate", "Richtig-positiv-Rate"), font_size=26, color=MUTED).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.6))
        diag = DashedLine(ax.c2p(0, 0), ax.c2p(1, 1), color=MUTED, stroke_width=2, dash_length=0.1)
        t = ValueTracker(1.0)
        bar = always_redraw(lambda: DashedLine(line.n2p(t.get_value()) + DOWN * 0.15, line.n2p(t.get_value()) + UP * 0.85,
                                               color=HI, stroke_width=5, dash_length=0.08))
        pt = always_redraw(lambda: Dot(ax.c2p(*rates(t.get_value())), color=HI, radius=0.11))
        readout = always_redraw(lambda: MathTex(
            rf"t = {num(t.get_value(), 2)}", r"\quad", r"\text{TPR} = " + num(rates(t.get_value())[1], 2), r"\quad",
            r"\text{FPR} = " + num(rates(t.get_value())[0], 2), font_size=32).move_to(UP * 1.35))
        self.cue("Everything with a score at or above the threshold t counts as spam. Each t gives one point.",
                 "Alles mit einem Wert ab der Schwelle t gilt als Spam. Jedes t ergibt einen Punkt.")
        self.play(Create(ax), FadeIn(names), Create(diag), FadeIn(bar), FadeIn(pt), FadeIn(readout), run_time=1.2)
        self.wait(PACE * 0.6)

        trace = VGroup()
        self.cue("Lowering t catches more spam (up) and more normal mail (right): t = 0.8, 0.5, 0.3.",
                 "Sinkt t, fängt der Filter mehr Spam (nach oben) und mehr normale Mails (nach rechts): t = 0,8, 0,5, 0,3.")
        prev = (0.0, 0.0)
        stops = [0.8, 0.5, 0.3, 0.0]
        sweep = sorted({s for s, _ in EMAILS} | set(stops), reverse=True)
        for s in sweep:
            target = s if s in stops else s - 0.001
            self.play(t.animate.set_value(s), run_time=0.45, rate_func=linear)
            cur = rates(s)
            if cur != prev:
                seg = Line(ax.c2p(*prev), ax.c2p(*cur), color=HI, stroke_width=5)
                self.add(seg); trace.add(seg)
                prev = cur
            if s in (0.8, 0.5, 0.3):
                self.add(Dot(ax.c2p(*cur), color=HI, radius=0.07))
                self.wait(0.9)
        self.wait(PACE * 0.4)
        self.cue("The area under the curve is the AUC: 13 of 16 spam–normal pairs are ranked right, 13/16 ≈ 0.81.",
                 "Die Fläche unter der Kurve ist die AUC: 13 von 16 Spam-Normal-Paaren sind richtig gereiht, 13/16 ≈ 0,81.")
        area = Polygon(*[ax.c2p(*p) for p in ROC], ax.c2p(1, 0), stroke_width=0, fill_color=HI, fill_opacity=0.2)
        self.play(FadeIn(area), FadeOut(readout), run_time=0.8)
        res = MathTex(r"\text{AUC} = \tfrac{13}{16} \approx " + num(auc, 2), font_size=40, color=HI).move_to(UP * 1.35)
        self.play(Write(res))
        self.cue("The dashed diagonal is guessing (AUC 0.5); a perfect ranking reaches the top-left corner (AUC 1).",
                 "Die gestrichelte Diagonale ist Raten (AUC 0,5); eine perfekte Reihung erreicht die Ecke links oben (AUC 1).")
        self.wait(PACE * 2.8)
# ---------------------------------------------------------------- cosine similarity
cosv = lambda a, b: (a[0] * b[0] + a[1] * b[1]) / (math.hypot(*a) * math.hypot(*b))
QV = (3, 4)
assert (3 * 4 + 4 * 3, math.hypot(*QV), math.hypot(4, 3)) == (24, 5, 5) and abs(cosv(QV, (4, 3)) - 0.96) < 1e-12
assert abs(cosv(QV, (4, -3))) < 1e-12 and abs(cosv(QV, (-3, -4)) + 1) < 1e-12 and abs(cosv(QV, (6, 8)) - 1) < 1e-12


class CosineAngle(Clip):
    def construct(self):
        self.cue("Two embedding vectors, a = (3, 4) and b. Cosine similarity only looks at the angle between them.",
                 "Zwei Embedding-Vektoren, a = (3 | 4) und b. Die Kosinus-Ähnlichkeit schaut nur auf den Winkel dazwischen.")
        self.title("Cosine similarity is an angle", "Kosinus-Ähnlichkeit ist ein Winkel")
        plane = NumberPlane(x_range=[-5, 9, 1], y_range=[-5, 9, 1], x_length=5.6, y_length=5.6,
                            background_line_style=dict(stroke_color=MUTED, stroke_width=1, stroke_opacity=0.25),
                            axis_config=dict(color=MUTED, stroke_width=2)).move_to(UP * 0.9)
        o = plane.c2p(0, 0)
        a = Arrow(o, plane.c2p(*QV), buff=0, color=EXP, stroke_width=6, max_tip_length_to_length_ratio=0.12)
        al = MathTex("a = " + vec(3, 4), font_size=32, color=EXP).next_to(plane.c2p(*QV), LEFT, buff=0.15)
        self.play(Create(plane), GrowArrow(a), FadeIn(al), run_time=1.2)
        ang = ValueTracker(math.atan2(3, 4))     # b starts as (4, 3)
        R = 5
        bvec = lambda: (R * math.cos(ang.get_value()), R * math.sin(ang.get_value()))
        b = always_redraw(lambda: Arrow(o, plane.c2p(*bvec()), buff=0, color=LIN, stroke_width=6, max_tip_length_to_length_ratio=0.12))
        TA = math.atan2(4, 3)
        wrap = lambda d: (d + math.pi) % (2 * math.pi) - math.pi     # the smaller angle, signed

        def arc_ab():
            d = wrap(ang.get_value() - TA)
            return Arc(radius=0.55, arc_center=o, start_angle=TA, angle=d if abs(d) > 1e-3 else 1e-3, color=HI, stroke_width=4)
        arc = always_redraw(arc_ab)
        val = Num(0.96, num_decimal_places=2, font_size=44, color=HI, include_sign=False)
        head = MathTex(r"\cos(a, b) =", font_size=44, color=HI)
        read = VGroup(head, val).arrange(RIGHT, buff=0.2).move_to(DOWN * 2.8)
        val.add_updater(lambda m: m.set_value(cosv(QV, bvec())).next_to(head, RIGHT, buff=0.2))
        form = MathTex(r"\cos(a,b) = \frac{a\cdot b}{|a|\,|b|}", font_size=38).move_to(DOWN * 3.95)
        self.cue("b = (4, 3): a · b = 24, both lengths are 5, so cos = 24 / 25 = 0.96. Very similar.",
                 "b = (4 | 3): a · b = 24, beide Längen 5, also cos = 24 / 25 = 0,96. Sehr ähnlich.")
        self.play(GrowArrow(b), Create(arc), FadeIn(read), Write(form), run_time=1.2)
        self.add(b, arc)
        self.wait(PACE * 1.2)
        self.cue("Turn b to a right angle: cos = 0, unrelated.",
                 "b auf einen rechten Winkel drehen: cos = 0, nichts gemeinsam.")
        self.play(ang.animate.set_value(math.atan2(-3, 4)), run_time=1.8)
        self.wait(PACE * 0.8)
        self.cue("Opposite direction: cos = −1.",
                 "Entgegengesetzt: cos = −1.")
        self.play(ang.animate.set_value(math.atan2(-4, -3)), run_time=1.8)
        self.wait(PACE * 0.7)
        self.cue("Same direction, twice as long, b = (6, 8): cos = 1. Length does not matter, only direction.",
                 "Gleiche Richtung, doppelt so lang, b = (6 | 8): cos = 1. Die Länge zählt nicht, nur die Richtung.")
        self.play(ang.animate.set_value(math.atan2(4, 3) - 2 * math.pi), run_time=2.2)
        self.remove(b, arc)
        b2 = Arrow(o, plane.c2p(6, 8), buff=0, color=LIN, stroke_width=6, max_tip_length_to_length_ratio=0.12)
        b1 = Arrow(o, plane.c2p(3, 4), buff=0, color=LIN, stroke_width=6, max_tip_length_to_length_ratio=0.12)
        val.clear_updaters()
        self.play(ReplacementTransform(b1, b2), val.animate.set_value(1.0), run_time=1.0)
        bl = MathTex("b = " + vec(6, 8), font_size=32, color=LIN).next_to(plane.c2p(6, 8), RIGHT, buff=0.1)
        self.play(FadeIn(bl))
        self.wait(PACE * 2.5)


