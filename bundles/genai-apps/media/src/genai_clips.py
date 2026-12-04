"""Short explainer videos for the genai-apps bundle, made with Manim Community (MIT).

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
