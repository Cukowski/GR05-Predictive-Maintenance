"""Flat, outlined aviation illustrations for the milestone deck."""

from math import cos, pi, sin

from PIL import Image, ImageDraw

INK = '#183b32'
PAPER = '#fbf3df'
MINT = '#c8e4d1'
GREEN = '#4e8c72'
SKY = '#d4ebef'
GOLD = '#f3ca75'
ORANGE = '#ea754c'


class Sketch:
    """Draw symbols on a shared 100-unit coordinate system."""

    def __init__(self, draw, x, y, size):
        self.draw, self.x, self.y, self.scale = draw, x, y, size / 100

    def point(self, x, y):
        return round(self.x + x*self.scale), round(self.y + y*self.scale)

    def stroke(self, width):
        return max(1, round(width*self.scale))

    def line(self, points, color=INK, width=3):
        self.draw.line([self.point(x, y) for x, y in points],
                       fill=color, width=self.stroke(width), joint='curve')

    def polygon(self, points, color):
        self.draw.polygon([self.point(x, y) for x, y in points],
                          fill=color, outline=INK, width=self.stroke(3))

    def circle(self, x, y, radius, color, outline=INK, width=3):
        self.draw.ellipse([self.point(x-radius, y-radius), self.point(x+radius, y+radius)],
                          fill=color, outline=outline, width=self.stroke(width))

    def box(self, x, y, w, h, color, radius=4):
        self.draw.rounded_rectangle([self.point(x, y), self.point(x+w, y+h)],
                                    radius=self.stroke(radius), fill=color,
                                    outline=INK, width=self.stroke(3))


def airplane(s):
    s.polygon([(79, 17), (87, 11), (88, 22), (64, 49), (72, 75),
               (64, 83), (47, 66), (31, 82), (32, 92), (25, 95), (17, 83),
               (5, 75), (8, 68), (19, 69), (35, 52), (17, 36), (24, 28), (50, 36)], PAPER)
    s.line([(70, 24), (76, 20)], GREEN, 5)
    s.line([(27, 72), (64, 34)], GREEN, 3)
    s.line([(51, 52), (59, 43)], ORANGE, 5)


def tool(s):
    s.polygon([(25, 65), (57, 34), (54, 22), (66, 8), (78, 10), (65, 23),
               (76, 34), (89, 21), (91, 34), (76, 48), (64, 45), (36, 78),
               (30, 88), (19, 88), (11, 80), (13, 69)], MINT)
    s.circle(23, 77, 5, PAPER)
    s.line([(43, 63), (55, 50)], GREEN)


def clock(s):
    s.box(44, 5, 13, 15, GOLD)
    s.circle(50, 54, 38, GOLD)
    s.circle(50, 54, 29, PAPER, width=2)
    s.line([(50, 34), (50, 54), (65, 60)], INK, 4)
    s.circle(50, 54, 3, ORANGE, width=1)


def files(s):
    s.box(17, 28, 53, 57, SKY)
    s.box(27, 18, 53, 57, MINT)
    s.box(37, 9, 53, 57, PAPER)
    s.line([(48, 24), (77, 24)], ORANGE, 4)
    for y in (36, 46, 55):
        s.line([(48, y), (77, y)], GREEN, 2.5)


def screen(s):
    s.box(10, 15, 80, 60, MINT, 8)
    s.box(19, 24, 62, 39, INK, 5)
    s.line([(25, 48), (34, 48), (41, 35), (49, 55), (57, 39), (63, 48), (75, 48)], GOLD)
    s.line([(50, 75), (50, 87), (28, 87), (72, 87)], INK, 3.5)


def chart(s):
    s.box(9, 11, 82, 73, PAPER, 6)
    s.line([(22, 24), (22, 70), (79, 70)], INK, 2.5)
    s.box(29, 52, 14, 18, MINT, 2)
    s.box(45, 40, 14, 30, GREEN, 2)
    s.box(61, 27, 14, 43, ORANGE, 2)


def linear(s):
    s.box(6, 10, 87, 76, PAPER, 7)
    s.line([(20, 22), (20, 71), (80, 71)], INK, 2.5)
    s.line([(26, 66), (78, 27)], GREEN, 3)
    for x,y in ((31, 57), (39, 62), (52, 42), (65, 46), (75, 30)):
        s.circle(x, y, 4.3, ORANGE, width=1.8)


def tree(s):
    s.line([(15, 77), (28, 47), (40, 77), (28, 47), (50, 21),
            (72, 47), (58, 77), (72, 47), (85, 77)], INK, 2.6)
    for x,y,r,color in ((50, 19, 10, ORANGE), (28, 47, 9, GOLD), (72, 47, 9, GOLD),
                         (15, 77, 7, MINT), (40, 77, 7, MINT), (58, 77, 7, MINT), (85, 77, 7, MINT)):
        s.circle(x, y, r, color, width=2.5)


def calendar(s):
    s.box(13, 17, 74, 69, PAPER, 6)
    s.box(13, 17, 74, 24, ORANGE, 5)
    s.line([(31, 10), (31, 26)], INK, 4)
    s.line([(69, 10), (69, 26)], INK, 4)
    for i in range(6):
        s.circle(31+19*(i%3), 55+16*(i//3), 3.6, GREEN, width=1)


def talk(s):
    s.box(12, 10, 57, 43, GOLD, 9)
    s.polygon([(33, 51), (28, 63), (46, 52)], GOLD)
    s.box(36, 39, 55, 41, MINT, 9)
    s.polygon([(72, 79), (80, 90), (82, 79)], MINT)
    for i in range(3):
        s.circle(52+i*11, 59, 2.3, INK, width=1)


def shield(s):
    s.polygon([(50, 8), (82, 23), (79, 60), (68, 77), (50, 90),
               (32, 77), (21, 60), (18, 23)], MINT)
    s.line([(33, 49), (46, 61), (68, 35)], GREEN, 6)


def source(s):
    s.box(15, 16, 70, 72, SKY, 7)
    s.line([(16, 36), (84, 36)], INK)
    s.circle(27, 26, 2.7, ORANGE, width=1)
    s.circle(37, 26, 2.7, GOLD, width=1)
    s.line([(37, 73), (64, 46), (64, 63)], GREEN, 4)
    s.line([(64, 46), (47, 46)], GREEN, 4)


GLYPHS = {
    'plane': airplane, 'tool': tool, 'clock': clock, 'files': files, 'screen': screen,
    'bars': chart, 'linear': linear, 'tree': tree, 'calendar': calendar, 'talk': talk,
    'shield': shield, 'source': source,
}


def glyph(kind, size):
    image = Image.new('RGBA', (size, size))
    GLYPHS[kind](Sketch(ImageDraw.Draw(image), 0, 0, size))
    return image


def illustration(kind, width, height, color):
    image = Image.new('RGB', (width, height), color)
    draw = ImageDraw.Draw(image)
    cx, cy = width//2, height//2
    for x in range(21, width-14, 25):
        for y in range(21, height-14, 25):
            draw.ellipse((x, y, x+2, y+2), fill='#8fae9e')
    radius = min(width, height)*0.37
    draw.ellipse((cx-radius+4, cy-radius+5, cx+radius+4, cy+radius+5), fill=INK)
    draw.ellipse((cx-radius, cy-radius, cx+radius, cy+radius), fill=PAPER, outline=INK, width=3)
    size = round(radius*1.53)
    GLYPHS[kind](Sketch(draw, cx-size//2, cy-size//2, size))
    for x,y in ((round(width*.16), round(height*.23)), (round(width*.86), round(height*.73))):
        draw.line((x-8, y, x+8, y), fill=INK, width=2)
        draw.line((x, y-8, x, y+8), fill=INK, width=2)
    return image


def cubic(start, first, second, end):
    """Sample a blade curve from the home page's SVG path."""
    return [
        tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*d
              for a,b,c,d in zip(start, first, second, end))
        for t in (step/12 for step in range(13))
    ]


FAN_BLADE = (
    cubic((279,235), (247,199), (205,135), (218,79))
    + cubic((218,79), (243,69), (266,67), (281,68))
    + cubic((281,68), (254,126), (295,172), (312,225))
)


def turbine(progress):
    """Draw the rotating cover fan, using the website's blade silhouette."""
    w,h = 638, 564
    image = Image.new('RGB', (w,h), INK)
    draw = ImageDraw.Draw(image)
    cx, cy = w//2, h//2
    for x in range(13, w, 28):
        draw.line((x,0,x,h), fill='#2d5447')
    for y in range(12, h, 28):
        draw.line((0,y,w,y), fill='#2d5447')

    for degree in range(0, 360, 6):
        angle = degree*pi/180
        inner = 261 if degree % 30 else 254
        draw.line((cx+inner*cos(angle), cy+inner*sin(angle),
                   cx+269*cos(angle), cy+269*sin(angle)), fill=GOLD, width=2)
    draw.ellipse((cx-235+10, cy-235+12, cx+235+10, cy+235+12), fill='#10271f')
    for radius,color in ((235, MINT), (218, GREEN), (207, PAPER), (194, '#224c3e')):
        draw.ellipse((cx-radius,cy-radius,cx+radius,cy+radius), fill=color, outline='#10271f', width=5)

    turn = (progress*2 - progress*progress)*pi*0.83
    for blade in range(18):
        angle = blade*2*pi/18 + turn
        c,s = cos(angle)*0.78, sin(angle)*0.78
        points = [(cx+(x-300)*c-(y-300)*s, cy+(x-300)*s+(y-300)*c) for x,y in FAN_BLADE]
        color = [MINT, '#a2c9b2', '#75af96'][blade%3]
        draw.polygon(points, fill=color, outline='#10271f', width=3)

    for radius,color in ((61, GREEN), (50, PAPER), (25, GOLD)):
        draw.ellipse((cx-radius,cy-radius,cx+radius,cy+radius), fill=color, outline=INK, width=4)
    draw.arc((cx-40,cy-40,cx+40,cy+40), 240, 338, fill=ORANGE, width=4)
    for x,y in ((21, 22), (w-22, 22), (21, h-23), (w-22, h-23)):
        draw.ellipse((x-4,y-4,x+4,y+4), fill=GOLD)
    return image


def reading_flow(progress):
    """Illustrate movement from multiple sensor readings to one flight row."""
    image = Image.new('RGB', (1444, 80), MINT)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((1, 1, 1442, 78), radius=23, fill=MINT, outline=INK, width=3)
    for x in range(105, 1320, 18):
        draw.line((x, 40, x+9, 40), fill=GREEN, width=3)
    for offset in (0, 15, 30):
        x = 28+offset
        draw.rounded_rectangle((x, 18, x+36, 62), radius=5, fill=PAPER, outline=INK, width=2)
        for y in (29, 36, 43, 50):
            draw.line((x+8, y, x+28, y), fill=GREEN, width=2)
    x = 112+round(progress*1180)
    draw.polygon(((x-7, 28), (x+17, 40), (x-7, 52)), fill=ORANGE, outline=INK, width=2)
    files(Sketch(draw, 1347, 3, 74))
    return image
