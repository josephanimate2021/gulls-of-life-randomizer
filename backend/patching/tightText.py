#!/usr/bin/python3
"""
TODO: repurpose this file for the randomizer (thanks soaresden).
"""
import re
import sys

import yaml

LINE = 128          # pixels
SPACE = 4
# Characters that no text uses, for the alignments
THIN_SPACE = 0x9e   # 1 pixel
WIDE_SPACE = 0x9f   # 8 pixels
BLANK = {THIN_SPACE: 1, WIDE_SPACE: 8}
INVENTORY_GROUPS = (0x09, 0x30)
# Same tables as parseText.py
ACCENTS = dict(zip('ÀÂÄÆÇÈÉÊËÎÏÑÖŒÙÛÜàâäæçèéêëîïñöœùûü', list(range(0x80, 0x91)) + list(range(0xa0, 0xb1))))
LOWER = 'a-zàâäæçèéêëîïñöœùûü'
RAW = range(0xb8, 0xbc)  # A and B buttons, two characters each: not moved, 8 pixels

# \col(n): (attribute byte, color); see @textColorData in textbox.s
COLORS = {0: (0x80, 2), 1: (0x80, 1), 2: (0x81, 0), 3: (0x81, 1), 4: (0x81, 2)}


def font(data):
    """-> letters (16 bytes each, 1 = ink) moved to the left, widths"""
    out = bytearray()
    widths = bytearray()
    for c in range(256):
        g = [b ^ 0xff for b in data[c * 16:c * 16 + 16]]
        ink = 0
        for b in g:
            ink |= b
        if c in BLANK:
            out += bytes(16)
            widths.append(BLANK[c])
        elif c in RAW:
            out += bytes(g)
            widths.append(8)
        elif not ink:
            out += bytes(16)
            widths.append(SPACE)
        else:
            left = 8 - ink.bit_length()
            right = (ink & -ink).bit_length() - 1
            out += bytes((b << left) & 0xff for b in g)
            widths.append(min(8, 8 - left - right + 1))
    return out, widths


# ---- Texts
TOKEN = re.compile(r'\\x[0-9a-fA-F]{2}(?:\(\))?|\\[a-zA-Z0-9]+\([^)]*\)|'
                   r'\\(?:Link|link|Child|child|secret[12]|num[12]|opt|stop|heartpiece|slow|circle|club|diamond|'
                   r'spade|heart|up|down|left|right|abtn|bbtn|triangle|rectangle|n)(?:\(\))?|\\\\|.', re.S)
SYMBOLS = {'circle': [0x10], 'club': [0x11], 'diamond': [0x12], 'spade': [0x13], 'heart': [0x14],
           'up': [0x15], 'down': [0x16], 'left': [0x17], 'right': [0x18], 'abtn': [0xb8, 0xb9],
           'bbtn': [0xba, 0xbb], 'triangle': [0x7e], 'rectangle': [0x7f]}


def tokens(text):
    return TOKEN.findall(text)


def name(t):
    m = re.match(r'\\([a-zA-Z0-9]+?)(?:\(([^)]*)\))?$', t)
    return (m.group(1), m.group(2)) if m else (None, None)


def chars(t):
    """characters drawn by a token (None: unknown)"""
    if t in ACCENTS:
        return [ACCENTS[t]]
    if not t.startswith('\\'):
        if ord(t) > 0x7e:
            raise Exception('Unknown character: ' + t)
        return [ord(t)]
    if t == '\\\\':
        return [ord('\\')]
    m = re.match(r'\\x([0-9a-fA-F]{2})', t)
    if m:
        return [int(m.group(1), 16)]
    n, _ = name(t)
    if n in SYMBOLS:
        return SYMBOLS[n]
    if n in ('Link', 'link', 'Child', 'child'):
        return [0x57] * 5       # 'W'
    if n in ('num1', 'num2'):
        return [0x30] * 3
    if n in ('col', 'sfx', 'slow', 'speed', 'pos', 'stop', 'wait'):
        return []
    return None


def columns(line):
    """length of a line in the original 16 column layout (None: unknown)"""
    n = 0
    for t in tokens(line):
        k = name(t)[0]
        if k in ('item', 'sym', 'opt'):
            n += 1
        elif chars(t) is None:
            return None
        else:
            n += len(chars(t))
    return n


class Pen:
    """same computation as balladeTightText.s"""

    def __init__(self, widths, color):
        self.w = widths
        self.color = color
        self.pen = self.ink = 0
        self.tile = {}

    def align(self):
        if self.pen & 7:
            gap = 0 if self.pen == self.ink else 2
            self.pen = (self.ink + gap + 7) & ~7

    def put(self, c):
        w = self.w[c]
        if c != 0x20 and c not in BLANK:
            t = self.pen >> 3
            if self.pen & 7 and self.tile.get(t, self.color) != self.color:
                self.align()
                t = self.pen >> 3
            self.tile[t] = self.color
            self.tile[(self.pen + w - (2 if w < 8 else 1)) >> 3] = self.color
            self.pen += w
            self.ink = self.pen
        else:
            self.pen += w

    def add(self, text):
        for t in tokens(text):
            k, p = name(t)
            if k == 'col':
                p = int(p, 0)
                self.color = p if p >= 0x80 else COLORS[p][0]
            elif k in ('item', 'sym', 'opt'):
                self.align()
                self.tile[self.pen >> 3] = self.color
                self.pen += 8
                self.ink = self.pen
            else:
                for c in chars(t) or []:
                    self.put(c)

    def copy(self):
        p = Pen(self.w, self.color)
        p.pen, p.ink, p.tile = self.pen, self.ink, dict(self.tile)
        return p


TABLE = re.compile(r'  +(?=[-+]?[0-9]|\\num)')       # columns of numbers


def fixed(line, before='', after=''):
    """line that must stay alone"""
    if columns(line) is None:       # \call, \jump, \secret, \cmd8, \heartpiece
        return True
    line = plain(line)
    return bool(re.search(r'\\opt|\\num2|^ ', line) or TABLE.search(line)
                or (TABLE.search(before) or TABLE.search(after)) and re.search(r'[0-9]', line))


def ends(line):
    """the next line never joins this one"""
    return bool(re.search(r'\\stop(\(\))?$|\\(up|down|left|right)(\(\))?$|\\wait\([^)]*\)$', line))


START = re.compile(r'\\(sfx|pos)\(')     # commands that made the first line shorter


def plain(text):
    return re.sub(r'\\(col|sfx|speed|slow|pos)\([^)]*\)', '', text)


def corpus(texts):
    words = set()
    for text in texts:
        for line in text.split('\n'):
            words.update(w.strip('.,!?:;"()').lower() for w in plain(line).replace('\\stop', '').split(' '))
    return words


def join(a, b, words):
    """two lines -> one, or None (word cut in two, we don't know how to put it together)"""
    if re.search(r'[%s0-9}]-$' % LOWER, a):
        left, right = plain(a).split(' ')[-1].lower(), re.split(r'[ .,!?:;]|\\stop', plain(b))[0].lower()
        if left + right in words or re.match(r'(je|tu|il|elle|on|nous|vous|ils|elles|ce|le|la|les|lui|moi|toi|t-.*|'
                                             r'être|même|mère)$', right):
            return a + b
        if left[:-1] + right in words:
            return a[:-1] + b
        return None
    return a + ' ' + b


def soft(a, b):
    """was the line break there only because the next word didn't fit?"""
    word = re.split(r' ', b)[0]
    if columns(a) + 1 + (columns(word) or 0) > 16:
        return True
    # It would have fit: new line on purpose, unless it's in the middle of a sentence
    start = START.match(a)
    a, b = plain(a), plain(b)
    if re.search(r'[.!?:;"]$', a) or not a:
        return False
    return bool(re.match(r"[%s0-9]" % LOWER, b)) or start is not None


def align(paragraphs, widths):
    """tables: the numbers end at the same position"""
    def width(t):
        pen = Pen(widths, COLORS[0][0])
        pen.add(t)
        return pen.pen

    i = 0
    while i < len(paragraphs):
        rows = []
        while i < len(paragraphs):
            m = re.match(r'(\S.*?) +([-+]?[0-9]+)( .*|$)', paragraphs[i][0])
            if not m or rows and m.group(3) != rows[0][3]:
                break
            rows.append((i, m.group(1), m.group(2), m.group(3)))
            i += 1
        if len(rows) > 1 and any(TABLE.search(paragraphs[k][0]) for k, _, _, _ in rows):
            right = max(width(a) + width(n) for _, a, n, _ in rows) + 8
            for k, a, n, rest in rows:
                pad = right - width(a) - width(n)
                paragraphs[k][0] = (a + '\\x%02x' % WIDE_SPACE * (pad // 8) + ' ' * (pad % 8 // 4)
                                    + '\\x%02x' % THIN_SPACE * (pad % 4) + n + rest)
                paragraphs[k][1] = True
        else:
            i += 1


def fill(line, widths, color):
    """-> a paragraph cut in lines, color at the end"""
    out = []
    cur = ''
    pen = Pen(widths, color)
    for word in re.sub(' +', ' ', line).split(' '):
        test = pen.copy()
        test.add((' ' if cur else '') + word)
        if cur and test.ink > LINE + 1:     # the last pixel is the space after the letter
            out.append(cur)
            cur = word
            pen = Pen(widths, pen.color)
            pen.add(word)
        else:
            cur += (' ' if cur else '') + word
            pen = test
    return out + [cur], pen.color


def center(line, widths):
    """a line that was centered with spaces, or None"""
    m = re.match(r'((?:\\(?:col|sfx|speed|slow|pos)\([^)]*\))*)( +)(\S.*)$', line)
    if not m or '\\opt' in line or columns(line) is None:
        return None
    spaces, rest = len(m.group(2)), m.group(3)
    if abs(spaces - (16 - spaces - columns(rest))) > 1:
        return None
    pen = Pen(widths, COLORS[0][0])
    pen.add(m.group(1) + rest)
    pad = (LINE - (pen.ink - 1)) // 2
    return (m.group(1) + '\\x%02x' % WIDE_SPACE * (pad // 8) + ' ' * (pad % 8 // 4)
            + '\\x%02x' % THIN_SPACE * (pad % 4) + rest)


def wrap(text, widths, words):
    if re.search(r'\\x(%02x|%02x)' % tuple(BLANK), text, re.I):
        raise Exception('This character is used for the alignments: ' + text)
    # Punctuation right after a colored word, and an elided article right before it: same color. The
    # palettes are different and can't share a tile, this would leave a hole.
    text = re.sub(r'(\\col\([234]\)(?:(?!\\col).)+)\\col\(0\)([.,!?:;]+)', r'\1\2\\col(0)', text, flags=re.S)
    text = re.sub(r"(?<![\w'])(\w')(\\col\([234]\))", r'\2\1', text)

    lines = text.split('\n')
    alone = [fixed(*l) for l in zip(lines, [''] + lines, lines[1:] + [''])]
    paragraphs = [[lines[0], alone[0]]]
    for i in range(1, len(lines)):
        a, b = lines[i - 1:i + 1]
        new = None
        if not alone[i - 1] and not alone[i] and not ends(a) and soft(a, b):
            new = join(paragraphs[-1][0], b, words)
        if alone[i - 1] and TABLE.search(a) and re.match(r'[%s]+$' % LOWER, b):
            new = paragraphs[-1][0] + ' ' + b       # unit alone on its line
        if new is None:
            paragraphs.append([b, alone[i]])
        else:
            paragraphs[-1][0] = new

    align(paragraphs, widths)

    color = COLORS[0][0]
    out = []
    i = 0
    while i < len(paragraphs):
        line, keep = paragraphs[i]
        i += 1
        if keep:
            pen = Pen(widths, color)
            # Runs of spaces (alignment): 8 pixels each, like the original
            line = center(line, widths) or re.sub(r'^ +|  +', lambda m: '\\x%02x' % WIDE_SPACE * len(m.group(0)), line)
            pen.add(line)
            if columns(line) is not None and pen.ink > LINE + 1:
                raise Exception('Line too long (%d pixels): %s' % (pen.ink, line))
            out.append(line)
            color = pen.color
            continue
        rows, end = fill(line, widths, color)
        # A word left alone at the end of a sentence: the next sentence goes on, on the same line
        while (len(rows) > 1 and ' ' not in plain(rows[-1]) and re.search(r'[.!?]$', plain(rows[-1]))
               and not ends(rows[-1]) and i < len(paragraphs) and not paragraphs[i][1] and paragraphs[i][0]):
            line += ' ' + paragraphs[i][0]
            i += 1
            rows, end = fill(line, widths, color)
        out += rows
        color = end
    return '\n'.join(out)


def main():
    mode, fontfile, a, b = sys.argv[1:5]
    glyphs, widths = font(open(fontfile, 'rb').read())
    if mode == 'font':
        open(a, 'wb').write(glyphs)
        open(b, 'wb').write(widths)
        # Rows of a letter moved by n pixels to the right, inverted: what stays in the tile, then
        # what goes in the next one
        open(sys.argv[5], 'wb').write(bytes(((b << 8 >> n) >> part & 0xff) ^ 0xff for n in range(8)
                                            for part in (8, 0) for b in range(256)))
        return
    loader = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)
    dumper = getattr(yaml, 'CSafeDumper', yaml.SafeDumper)
    doc = yaml.load(open(a, encoding='utf-8'), Loader=loader)
    entries = [e for g in doc['groups'] for e in g['data']]
    words = corpus(e['text'] for e in entries)
    # A text inserted in the middle of a line keeps its own line breaks
    inline = set()
    for e in entries:
        inline.update(re.findall(r'\\call\((TX_\w+)\)(?!\\|\n|$)', e['text']))
    before = after = 0
    for g in doc['groups']:
        for e in g['data']:
            names = e['name'] if isinstance(e['name'], list) else [e['name']]
            before += e['text'].count('\n')
            if not inline.intersection(names) and g['group'] not in INVENTORY_GROUPS:
                e['text'] = wrap(e['text'], widths, words)
                # Goes on with the next text, which was wrapped as if it started on a new line
                if e.get('null_terminator', True) is False and not re.search(
                        r'\\n$|\n$|\\(jump|cmd8|call)\([^)]*\)$|\\stop(\(\))?$', e['text']):
                    e['text'] += '\\n'
            after += e['text'].count('\n')
    yaml.dump(doc, open(b, 'w', encoding='utf-8', newline='\n'), Dumper=dumper, allow_unicode=True, width=1000)
    print('Tight text: %d line breaks -> %d' % (before, after))


if __name__ == '__main__':
    main()
