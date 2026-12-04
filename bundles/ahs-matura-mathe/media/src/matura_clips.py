"""Short explainer videos for the ahs-matura-mathe bundle, made with Manim Community (MIT).

Render (from this folder, needs manim 0.22, LaTeX, dvisvgm and ffmpeg):
    ./render.sh            # all clips, English and German
Each scene writes its captions as WebVTT next to the video (env PTF_VTT), with the
cue times taken from the animation itself. Every number shown is computed here and
checked with assert before anything is drawn.
"""
import math
import os

from manim import *

LANG = os.environ.get("PTF_LANG", "en")
DE = LANG == "de"

config.pixel_width, config.pixel_height = 720, 900   # portrait, phone-friendly
config.frame_width, config.frame_height = 8, 10
config.background_color = "#FBFAF7"
INK, MUTED, EXP, LIN, HI = "#1F2328", "#6B7280", "#C2410C", "#2563EB", "#047857"
Tex.set_default(color=INK)
MathTex.set_default(color=INK)


def num(v, nd=1):
    """A number as LaTeX, with a decimal comma in German."""
    s = f"{v:.{nd}f}"
    return s.replace(".", "{,}") if DE else s


def T(en, de):
    return de if DE else en


class Clip(Scene):
    """Title at the top, captions collected as cues."""

    def setup(self):
        self.cues = []

    def cue(self, en, de):
        self.cues.append((self.renderer.time, T(en, de)))

    def title(self, en, de):
        t = Tex(T(en, de), font_size=44).to_edge(UP, buff=0.4)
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


def axes(xr, yr, xl=6.2, yl=5.6, numbers=True):
    return Axes(x_range=xr, y_range=yr, x_length=xl, y_length=yl, tips=False,
                axis_config=dict(color=MUTED, font_size=26, include_numbers=numbers,
                                 decimal_number_config=dict(color=MUTED, num_decimal_places=0)))


PACE = 1.8   # waits are stretched so a caption can be read before the next one
BOTTOM_1, BOTTOM_2 = DOWN * 3.65, DOWN * 4.35   # two formula lines under the graph


# ---------------------------------------------------------------- exponential-functions
f_exp = lambda x: 2 * 1.5 ** x
g_lin = lambda x: 2 + 3 * x
assert all(abs(f_exp(x + 1) - 1.5 * f_exp(x)) < 1e-12 for x in range(7))
assert (round(f_exp(1), 1), round(f_exp(2), 1), round(f_exp(5), 1), round(f_exp(6), 1)) == (3.0, 4.5, 15.2, 22.8)
assert all(g_lin(x + 1) - g_lin(x) == 3 for x in range(7)) and f_exp(7) < 36


class SameFactor(Clip):
    def construct(self):
        self.cue("Exponential growth: the same factor every step.",
                 "Exponentielles Wachstum: gleicher Faktor bei jedem Schritt.")
        self.title(r"Same \textbf{factor} every step", r"Gleicher \textbf{Faktor} pro Schritt")
        ax = axes([0, 7, 1], [0, 36, 10]).shift(UP * 0.3 + LEFT * 0.15)
        curve = ax.plot(f_exp, x_range=[0, 7], color=EXP, stroke_width=5)
        line = ax.plot(g_lin, x_range=[0, 7], color=LIN, stroke_width=4)
        flab = MathTex(rf"f(x)=2\cdot {num(1.5)}^x", color=EXP, font_size=34).move_to(ax.c2p(0.3, 33), aligned_edge=LEFT)
        glab = MathTex(r"g(x)=2+3x", color=LIN, font_size=34).move_to(ax.c2p(0.3, 27.5), aligned_edge=LEFT)
        self.play(Create(ax), run_time=0.8)
        self.cue("f(x) = 2 · 1.5^x starts at 2 and gets steeper.",
                 "f(x) = 2 · 1,5^x startet bei 2 und wird immer steiler.")
        self.play(Create(curve), FadeIn(flab), run_time=1.6)
        self.wait(PACE * 0.5)

        def step(x0, label, below=False):
            p0, p1, corner = ax.c2p(x0, f_exp(x0)), ax.c2p(x0 + 1, f_exp(x0 + 1)), ax.c2p(x0 + 1, f_exp(x0))
            run = Line(p0, corner, color=MUTED, stroke_width=3)
            rise = Arrow(corner, p1, buff=0, color=HI, stroke_width=5, max_tip_length_to_length_ratio=0.35)
            dots = VGroup(Dot(p0, color=EXP), Dot(p1, color=EXP))
            txt = MathTex(label, color=HI, font_size=32)
            txt.next_to(run, DOWN, buff=0.2).shift(RIGHT * 0.8) if below else txt.next_to(rise, RIGHT, buff=0.12)
            self.play(FadeIn(dots), Create(run), run_time=0.6)
            self.play(GrowArrow(rise), Write(txt), run_time=0.9)

        self.cue("From x = 1 to 2: 3 becomes 4.5, times 1.5.",
                 "Von x = 1 auf 2: aus 3 wird 4,5, also mal 1,5.")
        step(1, rf"3 \to {num(4.5)}\;(\times {num(1.5)})")
        self.wait(PACE * 0.6)
        self.cue("From x = 5 to 6: 15.2 becomes 22.8, again times 1.5.",
                 "Von x = 5 auf 6: aus 15,2 wird 22,8, wieder mal 1,5.")
        step(5, rf"{num(15.2)} \to {num(22.8)}\;(\times {num(1.5)})", below=True)
        self.wait(PACE * 0.8)
        self.cue("So f(x + 1) = 1.5 · f(x).", "Also gilt f(x + 1) = 1,5 · f(x).")
        rule = MathTex(rf"f(x+1) = {num(1.5)}\cdot f(x)", font_size=40).move_to(BOTTOM_1)
        self.play(Write(rule))
        self.wait(PACE * 1.2)
        self.cue("The line g(x) = 2 + 3x adds 3 per step instead.",
                 "Die Gerade g(x) = 2 + 3x addiert dagegen 3 pro Schritt.")
        self.play(Create(line), FadeIn(glab), run_time=1.2)
        self.play(FadeIn(MathTex(r"g(x+1) = g(x) + 3", color=LIN, font_size=40).move_to(BOTTOM_2), shift=UP * 0.3))
        self.wait(PACE * 2.5)


# ---------------------------------------------------------------- rates-of-change
f_sq = lambda x: x ** 2
X0 = 1
dq = lambda h: (f_sq(X0 + h) - f_sq(X0)) / h
H_STEPS = [1.5, 1, 0.5, 0.1]
assert all(abs(dq(h) - (2 + h)) < 1e-12 for h in H_STEPS + [0.01, 0.001])   # (x² at 1+h − 1)/h = 2 + h → 2


class SecantToTangent(Clip):
    def construct(self):
        self.cue("Average rate of change of f(x) = x² between 1 and 1 + h.",
                 "Mittlere Änderungsrate von f(x) = x² zwischen 1 und 1 + h.")
        self.title("From secant to tangent", "Von der Sekante zur Tangente")
        ax = axes([0, 3, 1], [0, 7, 1], yl=5.4).shift(UP * 0.4)
        curve = ax.plot(f_sq, x_range=[0, 2.62], color=EXP, stroke_width=5)
        flab = MathTex(r"f(x)=x^2", color=EXP, font_size=34).move_to(ax.c2p(0.25, 6.3), aligned_edge=LEFT)
        self.play(Create(ax), Create(curve), FadeIn(flab), run_time=1.4)

        h = ValueTracker(H_STEPS[0])
        P = Dot(ax.c2p(X0, f_sq(X0)), color=INK, radius=0.09)
        Q = always_redraw(lambda: Dot(ax.c2p(X0 + h.get_value(), f_sq(X0 + h.get_value())), color=LIN, radius=0.09))

        def secant():
            k = dq(h.get_value())
            a = max(-0.15, X0 - 1.3 / k)   # keep the line inside the axes: y from -0.3 to 7
            b = min(2.7, X0 + 6 / k)
            l = Line(ax.c2p(a, 1 + k * (a - X0)), ax.c2p(b, 1 + k * (b - X0)), color=LIN, stroke_width=4)
            return l
        sec = always_redraw(secant)
        # The slope shown with two decimals; LaTeX is cached per distinct value.
        readout = always_redraw(lambda: MathTex(
            rf"h = {num(h.get_value(), 2)}", r"\qquad",
            rf"\frac{{f(1+h)-f(1)}}{{h}} = {num(dq(h.get_value()), 2)}", font_size=34, color=LIN).move_to(BOTTOM_1))
        self.cue("For h = 1.5 the secant has slope 3.5.",
                 "Bei h = 1,5 hat die Sekante die Steigung 3,5.")
        self.play(FadeIn(P), FadeIn(Q), Create(sec), FadeIn(readout), run_time=1.0)
        self.wait(PACE * 1.2)
        self.cue("h shrinks to 1, 0.5, 0.1: the slope becomes 3, 2.5, 2.1.",
                 "h wird 1, 0,5, 0,1: die Steigung wird 3, 2,5, 2,1.")
        for target in H_STEPS[1:]:
            self.play(h.animate.set_value(target), run_time=1.3)
            self.wait(PACE * 0.6)
        self.cue("As h → 0 the secant becomes the tangent: f′(1) = 2.",
                 "Für h → 0 wird die Sekante zur Tangente: f′(1) = 2.")
        tangent = Line(ax.c2p(0.35, 1 + 2 * (0.35 - 1)), ax.c2p(2.7, 1 + 2 * (2.7 - 1)), color=HI, stroke_width=5)
        self.play(h.animate.set_value(0.01), run_time=1.0)
        self.remove(Q, sec)
        self.play(ReplacementTransform(secant(), tangent), FadeOut(readout), run_time=0.6)
        result = MathTex(r"\lim_{h\to 0}\frac{f(1+h)-f(1)}{h} = f'(1) = 2", color=HI, font_size=36).move_to(BOTTOM_1)
        self.play(Write(result))
        self.cue("Secant: average rate. Tangent: instantaneous rate.",
                 "Sekante: mittlere, Tangente: momentane Änderungsrate.")
        self.play(FadeIn(Tex(T("secant: average rate $\\to$ tangent: instantaneous rate",
                                "Sekante: mittlere $\\to$ Tangente: momentane Änderungsrate"),
                              font_size=30, color=MUTED).set(width=7.4).move_to(BOTTOM_2)))
        self.wait(PACE * 2.5)


# ---------------------------------------------------------------- integrals
A, B = 0, 2
lower = lambda n: sum(f_sq(A + i * (B - A) / n) * (B - A) / n for i in range(n))   # left sum = lower sum, x² rises on [0, 2]
N_STEPS = [4, 8, 16, 64]
for n in N_STEPS:
    assert abs(lower(n) - (2 / n) ** 3 * (n - 1) * n * (2 * n - 1) / 6) < 1e-12
assert [round(lower(n), 2) for n in N_STEPS] == [1.75, 2.19, 2.42, 2.6]
assert abs(B ** 3 / 3 - 8 / 3) < 1e-12 and round(8 / 3, 2) == 2.67


class AreaAsSum(Clip):
    def construct(self):
        self.cue("The area under f(x) = x² from 0 to 2.",
                 "Die Fläche unter f(x) = x² von 0 bis 2.")
        self.title("Area as a sum of rectangles", "Fläche als Summe von Rechtecken")
        ax = axes([0, 2.5, 0.5], [0, 5, 1], yl=5.4).shift(UP * 0.4)
        ax.x_axis.numbers.set_opacity(0)
        ax.x_axis.add_labels({0: MathTex("0", font_size=26, color=MUTED), 1: MathTex("1", font_size=26, color=MUTED),
                              2: MathTex("2", font_size=26, color=MUTED)})
        curve = ax.plot(f_sq, x_range=[0, 2.2], color=EXP, stroke_width=5)
        flab = MathTex(r"f(x)=x^2", color=EXP, font_size=34).move_to(ax.c2p(0.15, 4.5), aligned_edge=LEFT)
        self.play(Create(ax), Create(curve), FadeIn(flab), run_time=1.4)

        def rects(n):
            return ax.get_riemann_rectangles(curve, x_range=[A, B], dx=(B - A) / n, input_sample_type="left",
                                             color=[LIN, HI], fill_opacity=0.55, stroke_width=1 if n < 32 else 0.3,
                                             stroke_color=WHITE)

        def label(n):
            return MathTex(rf"n = {n}:", r"\quad", rf"\text{{{T('sum', 'Summe')}}} = {num(lower(n), 2)}",
                           font_size=36, color=LIN).move_to(BOTTOM_1)
        r, lab = rects(N_STEPS[0]), label(N_STEPS[0])
        self.cue("4 rectangles: together 1.75.",
                 "4 Rechtecke: zusammen 1,75.")
        self.play(Create(r), FadeIn(lab), run_time=1.2)
        self.wait(PACE * 1.2)
        self.cue("Narrower rectangles fit better: 8 give 2.19, 16 give 2.42, 64 give 2.60.",
                 "Schmalere passen besser: 8 ergeben 2,19, 16 ergeben 2,42, 64 ergeben 2,60.")
        for n in N_STEPS[1:]:
            r2, lab2 = rects(n), label(n)
            self.play(ReplacementTransform(r, r2), ReplacementTransform(lab, lab2), run_time=1.2)
            r, lab = r2, lab2
            self.wait(PACE * 0.8)
        self.cue("In the limit the sum becomes the integral: 8/3 ≈ 2.67.",
                 "Im Grenzwert wird die Summe zum Integral: 8/3 ≈ 2,67.")
        area = ax.get_area(curve, x_range=[A, B], color=HI, opacity=0.6)
        self.play(FadeOut(r), FadeIn(area), run_time=0.8)
        integral = MathTex(r"\int_0^2 x^2\,dx = \lim_{n\to\infty} \sum_{i=0}^{n-1} f(x_i)\,\Delta x = \tfrac{8}{3}",
                           font_size=32, color=HI).move_to(BOTTOM_1 + UP * 0.1)
        self.play(ReplacementTransform(lab, integral))
        self.play(FadeIn(MathTex(rf"\tfrac{{8}}{{3}} \approx {num(8 / 3, 2)}", font_size=34, color=MUTED).move_to(BOTTOM_2 + DOWN * 0.3)))
        self.wait(PACE * 2.5)


# ---------------------------------------------------------------- sine-functions
assert all(abs(math.sin(a + 2 * math.pi) - math.sin(a)) < 1e-12 for a in [0.3, 1, 2.5, 4])
assert abs(math.sin(math.pi / 2) - 1) < 1e-12 and abs(math.sin(3 * math.pi / 2) + 1) < 1e-12


class SineFromCircle(Clip):
    def construct(self):
        self.cue("A point runs around the unit circle at angle α.",
                 "Ein Punkt läuft mit dem Winkel α um den Einheitskreis.")
        self.title("The sine comes from the circle", "Der Sinus kommt vom Kreis")
        R = 1.2
        centre = LEFT * 2.6 + UP * 1.2
        circle = Circle(radius=R, color=MUTED, stroke_width=3).move_to(centre)
        cross = VGroup(Line(centre + LEFT * (R + 0.2), centre + RIGHT * (R + 0.2), color=MUTED, stroke_width=2),
                       Line(centre + DOWN * (R + 0.2), centre + UP * (R + 0.2), color=MUTED, stroke_width=2))
        ax = Axes(x_range=[0, 2 * PI + 0.01, PI / 2], y_range=[-1, 1, 1], x_length=4.4, y_length=2 * R, tips=False,
                  axis_config=dict(color=MUTED, stroke_width=2)).shift(RIGHT * 1.35)
        ax.shift(UP * (centre[1] - ax.c2p(0, 0)[1]))
        ticks = {PI / 2: r"\tfrac{\pi}{2}", PI: r"\pi", 3 * PI / 2: r"\tfrac{3\pi}{2}", 2 * PI: r"2\pi"}
        xl = VGroup(*[MathTex(s, font_size=26, color=MUTED).next_to(ax.c2p(x, 0), DOWN, buff=0.45) for x, s in ticks.items()])
        yl = VGroup(MathTex("1", font_size=26, color=MUTED).next_to(ax.c2p(0, 1), LEFT, buff=0.12),
                    MathTex("-1", font_size=26, color=MUTED).next_to(ax.c2p(0, -1), LEFT, buff=0.12))
        self.play(Create(circle), Create(cross), Create(ax), FadeIn(xl), FadeIn(yl), run_time=1.4)

        a = ValueTracker(0.0)
        pt = lambda: centre + R * np.array([math.cos(a.get_value()), math.sin(a.get_value()), 0])
        dot = always_redraw(lambda: Dot(pt(), color=EXP, radius=0.08))
        radius = always_redraw(lambda: Line(centre, pt(), color=EXP, stroke_width=3))
        height = always_redraw(lambda: Line(pt() * [1, 0, 0] + centre * [0, 1, 0], pt(), color=HI, stroke_width=6))
        arc = always_redraw(lambda: Arc(radius=0.35, start_angle=0, angle=max(a.get_value(), 1e-3), arc_center=centre, color=EXP, stroke_width=3))
        link = always_redraw(lambda: DashedLine(pt(), ax.c2p(a.get_value(), math.sin(a.get_value())), color=MUTED, stroke_width=2, dash_length=0.08))
        gdot = always_redraw(lambda: Dot(ax.c2p(a.get_value(), math.sin(a.get_value())), color=HI, radius=0.08))
        trace = always_redraw(lambda: ax.plot(math.sin, x_range=[0, max(a.get_value(), 1e-3)], color=HI, stroke_width=5))
        self.add(trace, radius, arc, height, link, dot, gdot)
        rule = MathTex(r"\text{" + T("height", "Höhe") + r"} = \sin\alpha", font_size=40, color=HI).move_to(DOWN * 1.6)
        self.cue("Its height is sin α; drawn over α, it traces the sine curve.",
                 "Seine Höhe ist sin α; über α aufgetragen entsteht die Sinuskurve.")
        self.play(FadeIn(rule))
        for target in [PI / 2, PI, 3 * PI / 2, 2 * PI]:
            self.play(a.animate.set_value(target), run_time=1.6, rate_func=linear)
            self.wait(PACE * 0.35)
        self.cue("After a full turn of 2π it repeats: the period is 2π.",
                 "Nach einer vollen Drehung um 2π wiederholt sich alles: Periode 2π.")
        period = MathTex(r"\sin(\alpha + 2\pi) = \sin\alpha", font_size=40).move_to(DOWN * 2.6)
        self.play(Write(period))
        note = Tex(T(r"period $2\pi$", r"Periode $2\pi$"), font_size=32, color=MUTED).move_to(DOWN * 3.5)
        self.play(FadeIn(note))
        self.wait(PACE * 2.5)
