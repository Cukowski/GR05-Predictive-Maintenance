"""Render the illustrated PowerPoint and its static PDF companion."""

from io import BytesIO

from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont, ImageOps
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

from milestone_art import (
    GOLD, GREEN, INK, MINT, ORANGE, PAPER, SKY, glyph, illustration, reading_flow, turbine,
)

WIDTH, HEIGHT, DPI = 1600, 900, 120
GUTTER, RIGHT = 78, 1522
LINK_X, LINK_Y, LINK_STEP, LINK_W, LINK_H = 86, 736, 480, 447, 52

WHITE = '#fffbef'
RUST = '#933b27'
MUTED = '#425c4f'
FONT = font_manager.findfont(font_manager.FontProperties(family='DejaVu Sans'))
BOLD = font_manager.findfont(font_manager.FontProperties(family='DejaVu Sans', weight='bold'))

SECTION_ART = {
    'Introduction': ('plane', MINT), 'Theory': ('clock', GOLD), 'Business case': ('tool', GOLD),
    'Project plan': ('calendar', MINT), 'Deliverables': ('files', MINT),
    'Data source': ('source', SKY), 'Data understanding': ('screen', SKY),
    'Data preparation': ('files', SKY), 'Descriptive analysis': ('bars', MINT),
    'Algorithms': ('tree', MINT), 'Next steps': ('calendar', GOLD), 'Q&A': ('talk', GOLD),
    'Sources': ('source', SKY),
}


def inches(pixels):
    return Inches(pixels / DPI)


def rgb(color):
    return RGBColor.from_string(color.lstrip('#'))


def split_lines(text, font, width):
    lines = []
    for paragraph in text.split('\n'):
        line = ''
        for word in paragraph.split():
            candidate = f'{line} {word}'.strip()
            if line and font.getlength(candidate) > width:
                lines.append(line)
                line = word
            else:
                line = candidate
        lines.append(line)
    return lines


def add_transition(slide, effect):
    transition = OxmlElement('p:transition')
    transition.set('spd', 'fast')
    transition.set('advClick', '1')
    child = OxmlElement(f'p:{effect}')
    if effect == 'push':
        child.set('dir', 'l')
    transition.append(child)
    slide._element.insert_element_before(transition, 'p:timing', 'p:extLst')


def motion_frames(draw_frame, seconds):
    frame_ms = 50
    frame_count = seconds * (1000 // frame_ms)
    frames = [draw_frame(frame / (frame_count-1)) for frame in range(frame_count)]
    stream = BytesIO()
    frames[0].save(stream, format='GIF', save_all=True, append_images=frames[1:], duration=frame_ms)
    stream.seek(0)
    return stream, frames[-1]


class SlideCanvas:
    def __init__(self, slide):
        self.slide = slide
        self.image = Image.new('RGB', (WIDTH, HEIGHT), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = rgb(PAPER)

    def text(self, value, x, y, width, size, *, bold=False, color=INK, max_height=220, link=None):
        font = ImageFont.truetype(BOLD if bold else FONT, size)
        lines = split_lines(value, font, width)
        line_height = round(size * 1.25)
        height = len(lines)*line_height + 5
        assert x+width <= WIDTH and y+height <= HEIGHT, (x, y, width, height, value)
        assert height <= max_height, (value, height, max_height)
        box = self.slide.shapes.add_textbox(inches(x), inches(y), inches(width), inches(height))
        tf = box.text_frame
        tf.clear()
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.word_wrap = False
        for i, line in enumerate(lines):
            para = tf.add_paragraph() if i else tf.paragraphs[0]
            run = para.add_run()
            run.text = line
            if link:
                run.hyperlink.address = link
            run.font.name = 'DejaVu Sans'
            run.font.size = Pt(size*0.6)
            run.font.bold = bold
            run.font.color.rgb = rgb(color)
            para.line_spacing = Pt(line_height*0.6)
            para.space_before = para.space_after = Pt(0)
            self.draw.text((x, y+i*line_height), line, fill=color, font=font)
        return height

    def box(self, x, y, w, h, color, *, radius=0, outline=0):
        shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
        shape = self.slide.shapes.add_shape(shape_type, inches(x), inches(y), inches(w), inches(h))
        if radius:
            shape.adjustments[0] = radius / min(w, h)
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb(color)
        if outline:
            shape.line.color.rgb = rgb(INK)
            shape.line.width = Pt(outline*0.6)
        else:
            shape.line.fill.background()
        self.draw.rounded_rectangle((x, y, x+w-1, y+h-1), radius=radius,
                                    fill=color, outline=INK if outline else None, width=outline or 1)

    def panel(self, x, y, w, h, color, radius=19):
        self.box(x+5, y+6, w, h, INK, radius=radius)
        self.box(x, y, w, h, color, radius=radius, outline=3)

    def picture(self, source, poster, x, y, alt):
        w, h = poster.size
        if source is None:
            source = BytesIO()
            poster.save(source, format='PNG')
            source.seek(0)
        self.image.paste(poster, (x, y), poster if poster.mode == 'RGBA' else None)
        pic = self.slide.shapes.add_picture(source, inches(x), inches(y), inches(w), inches(h))
        pic._element.nvPicPr.cNvPr.set('descr', alt)

    def icon(self, kind, size, x, y):
        self.picture(None, glyph(kind, size), x, y, '')

    def illustration(self, kind, x, y, w, h, color, alt=''):
        self.panel(x, y, w, h, color)
        self.picture(None, illustration(kind, w-24, h-24, color), x+12, y+12, alt)

    def bullets(self, points, x, y, width, size, gap, bottom=793):
        for point in points:
            self.box(x, y+size//2, 12, 12, ORANGE, radius=5, outline=2)
            y += self.text(point, x+29, y, width-29, size) + gap
        assert y-gap <= bottom, ('Body exceeds slide area', points, y)

    def cards(self, entries, y, height, *, label_size=34, body_size=28):
        gap = 23
        width = (RIGHT-GUTTER-gap*(len(entries)-1))//len(entries)
        for i, (label, body, color, icon) in enumerate(entries):
            x = GUTTER + i*(width+gap)
            self.panel(x, y, width, height, color)
            if icon:
                self.icon(icon, 60, x+width-87, y+18)
            header = self.text(label, x+25, y+29, width-(126 if icon else 50),
                               label_size, bold=True, max_height=97)
            self.text(body, x+25, y+61+header, width-50, body_size,
                      max_height=height-72-header)

    def chart(self, path, spec, color):
        self.panel(GUTTER, 282, 962, 487, WHITE)
        with Image.open(path) as original:
            chart = ImageOps.contain(original.convert('RGB'), (926, 453), Image.Resampling.LANCZOS)
        x = GUTTER+(962-chart.width)//2
        y = 282+(487-chart.height)//2
        self.picture(str(path), chart, x, y, spec['title'])
        self.panel(1064, 282, RIGHT-1064, 487, color)
        self.bullets(spec['bullets'], 1088, 320, 410, 25, 16, bottom=748)

    def link_row(self, links):
        for i, (label, url) in enumerate(links):
            x = LINK_X+i*LINK_STEP
            self.panel(x, LINK_Y, LINK_W, LINK_H, GOLD, radius=15)
            self.text(label+' ↗', x+17, LINK_Y+10, LINK_W-35,
                      23, bold=True, link=url)


def cover(canvas, spec):
    canvas.panel(78, 124, 710, 658, MINT, radius=28)
    canvas.panel(820, 124, 702, 658, INK, radius=28)
    canvas.box(109, 158, 401, 45, GOLD, radius=15, outline=2)
    canvas.text('PREDICTIVE MAINTENANCE', 124, 166, 367, 21, bold=True, max_height=33)
    canvas.text(spec['title'], 108, 231, 637, 67, bold=True, max_height=270)
    canvas.text(spec['bullets'][1], 111, 507, 573, 35, max_height=140)
    canvas.box(109, 677, 303, 57, WHITE, radius=17, outline=2)
    canvas.text('19 NOVEMBER 2026', 126, 691, 278, 24, bold=True)
    canvas.icon('plane', 141, 593, 617)

    canvas.text('TURBOFAN / FRONT VIEW', 849, 142, 580, 20, bold=True, color=WHITE)
    canvas.picture(*motion_frames(turbine, seconds=8), 851, 179, 'Illustrated turbofan with rotating fan blades')
    canvas.text('ENGINE ILLUSTRATION', 850, 750, 630, 16, bold=True, color=GOLD)


def live_body(canvas, spec, number, summary):
    points = spec['bullets']
    if number == 2:
        entries = [
            (label, text.removeprefix(label+' maintenance ').capitalize(), color, icon)
            for (label, color, icon), text in zip(
                [('Reactive', SKY, 'tool'), ('Preventive', MINT, 'clock'), ('Predictive', GOLD, 'bars')], points
            )
        ]
        canvas.cards(entries, 287, 238)
        canvas.panel(GUTTER, 563, RIGHT-GUTTER, 140, INK)
        canvas.text('REMAINING USEFUL LIFE', 108, 584, 1340, 21, bold=True, color=GOLD)
        canvas.text(points[-1].split('·')[-1].strip(), 108, 626, 1340, 34, bold=True, color=WHITE)
    elif number == 3:
        canvas.cards([('Overestimate RUL', 'Maintenance may be scheduled too late.', GOLD, 'clock'),
                      ('Underestimate RUL', 'Teams may service an engine earlier than needed.', MINT, 'tool')],
                     286, 208, label_size=35, body_size=31)
        canvas.bullets([*points[:2], points[-1]], 95, 542, 1390, 30, 16)
    elif number == 5:
        canvas.cards([('DS01 / DS02', 'Local HDF5 subsets from Kaggle', SKY, 'files'),
                      (f"{summary['readings']:,}", 'Ordered readings within flights', MINT, 'screen'),
                      (f"{summary['flights']:,}", 'Completed flights across 19 dataset-scoped histories', GOLD, 'plane')],
                     284, 230, label_size=40)
        canvas.text(points[-1], GUTTER, 565, 1420, 32, bold=True)
        canvas.link_row(spec['links'])
    elif number == 8:
        left, right = spec['panels']
        canvas.cards([(*left, SKY, 'files'), (*right, MINT, 'source')], 274, 228,
                     label_size=32, body_size=28)
        canvas.picture(*motion_frames(reading_flow, seconds=6), GUTTER, 511,
                       'Animated transfer from sensor readings to a flight row')
        canvas.bullets(points, GUTTER+16, 619, 1400, 28, 12)
    elif spec.get('equation'):
        canvas.panel(GUTTER, 283, 986, 102, MINT)
        canvas.text(spec['equation'], GUTTER+26, 312, 932, 31, bold=True, max_height=77)
        canvas.bullets(points, GUTTER+13, 422, 960, 30, 19)
        icon, color = ('linear', SKY) if number == 7 else ('tree', GOLD)
        canvas.illustration(icon, 1097, 283, 425, 479, color, 'Conceptual illustration of the model')
    elif number == 13:
        canvas.cards([('MAE', 'Average absolute error in flight cycles.', SKY, 'linear'),
                      ('RMSE', 'Gives more weight to large errors, also in flight cycles.', GOLD, 'bars')],
                     284, 216, label_size=42)
        canvas.bullets([points[0], points[-1]], GUTTER+18, 550, 1400, 32, 23)
    elif number == 14:
        entries = [(*[part.strip() for part in point.split('·', 1)], color, icon)
                   for point, color, icon in zip(points, [MINT, SKY, GOLD], ['linear', 'bars', 'files'])]
        canvas.cards(entries, 292, 259, label_size=30, body_size=28)
        canvas.panel(GUTTER, 605, RIGHT-GUTTER, 90, INK)
        canvas.text(points[-1], GUTTER+31, 628, 1380, 32, bold=True, color=WHITE)
    elif number == 15:
        canvas.panel(GUTTER, 276, RIGHT-GUTTER, 208, GOLD, radius=26)
        canvas.text('12:37–12:41', 106, 295, 1240, 86, bold=True)
        canvas.text('Four minutes for questions', 111, 414, 1200, 30)
        canvas.icon('talk', 182, 1300, 287)
        canvas.cards([('Slides 31–35', 'Data and preparation evidence', SKY, 'files'),
                      ('Slides 36–40', 'Descriptive findings and model details', MINT, 'bars')],
                     527, 224, label_size=35)


def render_slide(slide, spec, number, live_count, total, root, creators, summary):
    icon, color = SECTION_ART[spec['category']]
    if number == 7:
        icon = 'linear'
    canvas = SlideCanvas(slide)
    if 1 < number <= live_count:
        add_transition(slide, 'push' if number == 8 else 'fade')

    if number == 1:
        cover(canvas, spec)
    else:
        section = spec['section'].upper()
        pill_width = round(ImageFont.truetype(BOLD, 19).getlength(section))+36
        canvas.box(GUTTER, 91, pill_width, 38, color, radius=13, outline=2)
        canvas.text(section, GUTTER+17, 98, pill_width-28, 19, bold=True)
        canvas.text(spec['title'], GUTTER, 149, 1430, 50, bold=True, max_height=129)
        if spec.get('figure'):
            canvas.chart(root/spec['figure'], spec, color)
        elif number <= live_count:
            live_body(canvas, spec, number, summary)
        else:
            canvas.panel(GUTTER, 280, 961, 416, WHITE)
            canvas.bullets(spec['bullets'], 111, 309, 891, 29, 18, bottom=681)
            canvas.illustration(icon, 1075, 280, 447, 416, color)
            if spec.get('links'):
                canvas.link_row(spec['links'])

    canvas.box(GUTTER, 23, 101, 44, INK, radius=13)
    canvas.text('GR05', 91, 29, 85, 26, bold=True, color=WHITE)
    canvas.text('INDUSTRIAL ANALYTICS', 197, 37, 560, 18, bold=True, color=MUTED)
    if 1 < number <= live_count:
        canvas.box(1202, 45, 237, 4, GREEN, radius=2)
        canvas.box(1199+round(228*number/live_count), 36, 21, 21, ORANGE, radius=9, outline=2)
    canvas.icon(icon, 56, 1466, 17)
    canvas.box(GUTTER, 810, RIGHT-GUTTER, 2, INK)
    canvas.text(f'Creators: {creators}', GUTTER, 825, 1300, 19, color=MUTED)
    canvas.text(f"Presenter: {spec['presenter']}", GUTTER, 852, 1300, 19, color=MUTED)
    canvas.box(1393, 826, 128, 42, color, radius=14, outline=2)
    canvas.text(f'{number:02d} / {total:02d}', 1410, 834, 96, 20, bold=True)
    return canvas.image
