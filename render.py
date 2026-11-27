#!/usr/bin/env python3
"""Render THE WORLD front page for Friday 27 November 2026.

Layout: "Dispatch Ledger" — a black nameplate band, one lead story with a
drawn radar motif, then six numbered dispatch rows separated by hairlines,
and a source footer. No grid, no columns, no triptych.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
PAPER = (248, 245, 238)
INK = (22, 21, 19)
RED = (168, 35, 26)
GREY = (110, 103, 92)
HAIR = (207, 199, 180)
WHITE = (255, 255, 255)

SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"

MARGIN = 48
TEXT_W = W - 2 * MARGIN


def font(path, size):
    return ImageFont.truetype(path, size)


def split_lines(text, fnt, width, draw):
    """Greedy word wrap; returns a list of lines that all fit `width`."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if not cur:
                raise ValueError("single word too wide: %r" % word)
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def spaced(draw, xy, text, fnt, fill, tracking=2):
    """Draw text with manual letter tracking; returns width used."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x - xy[0]


def band(draw, issue):
    """Black nameplate band across the top, red rule beneath it."""
    draw.rectangle([0, 0, W, 72], fill=INK)
    name_f = font(SANS_B, 44)
    draw.text((MARGIN, 12), issue["paper"], font=name_f, fill=WHITE)
    date_f = font(SANS, 19)
    date = issue["dateline"]
    draw.text((W - MARGIN - draw.textlength(date, font=date_f), 26),
              date, font=date_f, fill=WHITE)
    draw.rectangle([0, 72, W, 75], fill=RED)


def lead_block(draw, issue):
    """Lead story: kicker, big headline, deck, radar motif at right."""
    lead = issue["lead"]
    y = 96
    kick_f = font(SANS_B, 20)
    spaced(draw, (MARGIN, y), lead["kicker"], kick_f, RED, tracking=3)
    y += 30
    head_f = font(SANS_B, 46)
    col_w = 700
    lines = split_lines(lead["headline"], head_f, col_w, draw)
    if len(lines) > 3:
        raise ValueError("lead headline needs %d lines" % len(lines))
    for line in lines:
        draw.text((MARGIN, y), line, font=head_f, fill=INK)
        y += 54
    y += 4
    deck_f = font(SERIF, 21)
    dlines = split_lines(lead["deck"], deck_f, col_w, draw)
    if len(dlines) > 2:
        raise ValueError("lead deck needs %d lines" % len(dlines))
    for line in dlines:
        draw.text((MARGIN, y), line, font=deck_f, fill=INK)
        y += 27
    # Radar motif: concentric rings, crosshair, one red blip.
    cx, cy = 878, 208
    for r, wdt in ((88, 2), (58, 2), (28, 2)):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                     outline=INK, width=wdt)
    draw.line([cx - 88, cy, cx + 88, cy], fill=INK, width=1)
    draw.line([cx, cy - 88, cx, cy + 88], fill=INK, width=1)
    draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=INK)
    bx, by = cx + 46, cy - 52
    draw.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=RED)
    draw.line([cx, cy, bx, by], fill=RED, width=2)
    cap_f = font(SANS, 13)
    cap = "KUWAIT AIRSPACE"
    draw.text((cx - draw.textlength(cap, font=cap_f) / 2, 306),
              cap, font=cap_f, fill=GREY)
    return max(y, 320)


def double_rule(draw, y):
    draw.rectangle([MARGIN, y, W - MARGIN, y + 2], fill=INK)
    draw.rectangle([MARGIN, y + 6, W - MARGIN, y + 7], fill=INK)
    return y + 16


def dispatch_rows(draw, issue, y):
    """Six numbered rows: badge, kicker, headline, deck, hairline."""
    rows = issue["rows"]
    if len(rows) != 6:
        raise ValueError("expected 6 rows, got %d" % len(rows))
    kick_f = font(SANS_B, 17)
    head_f = font(SANS_B, 29)
    deck_f = font(SERIF, 20)
    text_x = MARGIN + 66
    text_w = W - MARGIN - text_x
    for idx, row in enumerate(rows, start=2):
        top = y
        # Number badge.
        draw.rectangle([MARGIN, top, MARGIN + 46, top + 46], fill=INK)
        num = "%02d" % idx
        nf = font(SANS_B, 23)
        nw = draw.textlength(num, font=nf)
        draw.text((MARGIN + (46 - nw) / 2, top + 10), num,
                  font=nf, fill=WHITE)
        # Kicker, headline, deck.
        spaced(draw, (text_x, top + 2), row["kicker"], kick_f, RED,
               tracking=2)
        if draw.textlength(row["headline"], font=head_f) > text_w:
            raise ValueError("row headline too wide: %r" % row["headline"])
        draw.text((text_x, top + 24), row["headline"], font=head_f,
                  fill=INK)
        if draw.textlength(row["deck"], font=deck_f) > text_w:
            raise ValueError("row deck too wide: %r" % row["deck"])
        draw.text((text_x, top + 58), row["deck"], font=deck_f, fill=INK)
        # Hairline under every row but the last.
        if idx < 7:
            draw.line([MARGIN, top + 84, W - MARGIN, top + 84],
                      fill=HAIR, width=1)
        y = top + 92
    return y


def footer_line(draw, issue, y):
    src_f = font(SERIF, 16)
    draw.text((MARGIN, y), issue["footer"], font=src_f, fill=GREY)
    tag_f = font(SANS_B, 16)
    tag = issue["tagline"]
    draw.text((W - MARGIN - draw.textlength(tag, font=tag_f), y),
              tag, font=tag_f, fill=GREY)
    return y + 24


def assemble():
    with open(os.path.join(HERE, "news.json"), encoding="utf-8") as fh:
        issue = json.load(fh)
    canvas = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(canvas)
    band(draw, issue)
    y = lead_block(draw, issue)
    y = double_rule(draw, y + 14)
    y = dispatch_rows(draw, issue, y + 8)
    if y > 950:
        raise ValueError("rows end too low: %d" % y)
    footer_line(draw, issue, y + 14)
    out = os.path.join(HERE, "entry.png")
    canvas.save(out, "PNG", optimize=True)
    print("wrote %s (%dx%d)" % (out, W, H))


if __name__ == "__main__":
    assemble()
