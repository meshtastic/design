"""Meshtastic weather icons: one vector spec, rendered to SVG and to 1-bit bitmaps."""
import math

# Shape helpers. All coordinates are in a 24x24 viewBox.
def circle(cx, cy, r, cut=False):      return ("circle", (cx, cy, r), cut)
def rect(x, y, w, h, r=0.0, cut=False): return ("rect", (x, y, w, h, r), cut)
def poly(pts, cut=False):              return ("poly", (pts,), cut)
def line(pts, w, cut=False):           return ("line", (pts, w), cut)
def arc(cx, cy, r, a0, a1, w, cut=False): return ("arc", (cx, cy, r, a0, a1, w), cut)

def rays(cx, cy, r0, r1, w, n=8, phase=0.0):
    out = []
    for i in range(n):
        a = phase + i * 2 * math.pi / n
        out.append(line([(cx + r0*math.cos(a), cy + r0*math.sin(a)),
                         (cx + r1*math.cos(a), cy + r1*math.sin(a))], w))
    return out

def wave(y, x0, x1, amp, w, phase=0.0, steps=24):
    pts = [(x0 + (x1-x0)*i/steps, y + amp*math.sin(phase + 2*math.pi*i/steps)) for i in range(steps+1)]
    return line(pts, w)

# A cloud puff, reused by the cloudy icons.
def cloud(x, y, s=1.0):
    return [circle(x + 9.0*s, y + 10.6*s, 5.0*s),
            circle(x + 15.8*s, y + 12.0*s, 3.8*s),
            circle(x + 5.4*s, y + 13.2*s, 3.4*s),
            rect(x + 5.0*s, y + 12.6*s, 11.8*s, 5.0*s, 2.5*s)]

ICONS = {}

ICONS["sun"] = [circle(12, 12, 5.0)] + rays(12, 12, 7.2, 10.0, 2.2)

ICONS["moon"] = [circle(12.6, 12.0, 8.2), circle(17.4, 7.6, 7.4, cut=True)]

ICONS["cloud"] = cloud(2.2, 3.0)

ICONS["cloud_sun"] = (
    [circle(8.6, 8.0, 3.5)]
    + [line([(8.6 + 4.9*math.cos(math.radians(a)), 8.0 + 4.9*math.sin(math.radians(a))),
             (8.6 + 7.0*math.cos(math.radians(a)), 8.0 + 7.0*math.sin(math.radians(a)))], 2.0)
       for a in (180, 225, 270, 315)]
    # Knock a gap out of the sun so the cloud edge stays readable where they overlap.
    + [circle(11.4, 15.6, 5.8, cut=True), circle(16.6, 16.6, 4.5, cut=True),
       circle(7.2, 17.2, 4.1, cut=True), rect(6.1, 15.5, 12.2, 6.8, 3.4, cut=True)]
    + [circle(11.4, 15.6, 4.6), circle(16.6, 16.6, 3.4), circle(7.2, 17.2, 3.0),
       rect(7.2, 16.6, 10.0, 4.6, 2.3)]
)

ICONS["rain"] = cloud(2.6, 0.8, 0.86) + [
    line([(8.2, 16.6), (6.8, 20.6)], 2.1),
    line([(12.4, 17.4), (11.0, 21.4)], 2.1),
    line([(16.6, 16.6), (15.2, 20.6)], 2.1),
]

ICONS["snow"] = cloud(2.6, 0.8, 0.86) + [
    circle(8.0, 18.2, 1.6), circle(12.4, 19.6, 1.6), circle(16.8, 18.2, 1.6),
]

ICONS["storm"] = cloud(3.0, -2.6, 0.76) + [
    poly([(13.2, 12.4), (8.6, 12.4), (6.6, 18.0), (10.0, 18.0),
          (8.8, 23.2), (15.4, 16.4), (11.4, 16.4)]),
]

ICONS["snowflake"] = (
    [line([(12, 2.6), (12, 21.4)], 2.0),
     line([(3.9, 7.3), (20.1, 16.7)], 2.0),
     line([(3.9, 16.7), (20.1, 7.3)], 2.0)]
    + [line([(12, 5.2), (9.4, 2.8)], 1.8), line([(12, 5.2), (14.6, 2.8)], 1.8),
       line([(12, 18.8), (9.4, 21.2)], 1.8), line([(12, 18.8), (14.6, 21.2)], 1.8),
       line([(6.2, 8.6), (5.5, 5.2)], 1.8), line([(6.2, 8.6), (2.8, 9.3)], 1.8),
       line([(17.8, 15.4), (18.5, 18.8)], 1.8), line([(17.8, 15.4), (21.2, 14.7)], 1.8),
       line([(6.2, 15.4), (2.8, 14.7)], 1.8), line([(6.2, 15.4), (5.5, 18.8)], 1.8),
       line([(17.8, 8.6), (21.2, 9.3)], 1.8), line([(17.8, 8.6), (18.5, 5.2)], 1.8)]
)

ICONS["thermometer"] = [
    rect(9.4, 1.6, 5.2, 15.0, 2.6),
    circle(12.0, 18.0, 4.6),
    rect(11.0, 3.6, 2.0, 14.0, 1.0, cut=True),
    rect(11.0, 9.0, 2.0, 8.6, 1.0),
    circle(12.0, 18.0, 2.6),
    rect(16.0, 5.4, 3.6, 1.6, 0.8),
    rect(16.0, 9.2, 3.6, 1.6, 0.8),
    rect(16.0, 13.0, 3.6, 1.6, 0.8),
]

ICONS["droplet"] = [
    poly([(12.0, 1.4), (18.2, 13.4), (5.8, 13.4)]),
    circle(12.0, 14.4, 6.2),
]

ICONS["humidity"] = [
    poly([(16.4, 3.4), (20.9, 12.4), (11.9, 12.4)]),
    circle(16.4, 13.6, 4.5),
    line([(2.6, 8.0), (9.0, 8.0)], 2.0),
    line([(2.6, 12.8), (7.4, 12.8)], 2.0),
    line([(2.6, 17.6), (9.0, 17.6)], 2.0),
]

ICONS["gauge"] = [
    arc(12, 14.4, 8.4, 160, 20, 2.3),
    line([(12, 14.4), (15.4, 10.4)], 2.3),
    circle(12, 14.4, 2.1),
]

ICONS["wind"] = [
    line([(2.8, 7.2), (12.6, 7.2)], 2.1),
    arc(12.6, 4.6, 2.6, 300, 90, 2.1),
    line([(2.8, 12.4), (16.4, 12.4)], 2.1),
    arc(16.4, 15.0, 2.6, 270, 110, 2.1),
    line([(2.8, 17.6), (11.0, 17.6)], 2.1),
    arc(11.0, 20.2, 2.6, 270, 110, 2.1),
]

ICONS["haze"] = [
    line([(2.8, 5.8), (21.2, 5.8)], 2.2),
    line([(6.6, 10.4), (21.2, 10.4)], 2.2),
    line([(2.8, 15.0), (17.4, 15.0)], 2.2),
    line([(6.6, 19.6), (21.2, 19.6)], 2.2),
]
