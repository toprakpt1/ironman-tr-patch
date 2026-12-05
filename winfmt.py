"""Iron Man (A2M/Chimera) .win language-file reader/writer.

Text is stored in UTF-16LE in two kinds of slots inside records that start
with AB AB AB AB 02 07 64 00:

  * one "primary" slot after a 40 00 00 00 tag, with a length that INCLUDES
    the terminating NUL;
  * one or more "secondary" slots after an 0C 00 00 00 tag, each with a
    length that EXCLUDES the NUL. Simple records have exactly one such slot;
    records with embedded button glyphs have one per text segment.

Every slot ends with a run of 0xEF bytes. Patching writes the translation
inside that run and only changes the associated u32 length field, so the
file size and all other offsets stay exactly the same.
"""

import re
import struct
from dataclasses import dataclass, field

# The game's bitmap font only contains Latin-1 (plus a couple of dozen extra
# letters).  These Turkish letters are NOT in it: the renderer either reads
# past its glyph table ("Unhandled page fault", game quits) or silently draws
# the glyph of a different letter.  Fold them to the closest supported letter
# so the patch cannot crash the engine.
GLYPH_MAP = str.maketrans({
    '\u0130': 'I',   # İ
    '\u0131': 'i',   # ı
    '\u015f': 's',   # ş
    '\u015e': 'S',   # Ş
    '\u011f': 'g',   # ğ
    '\u011e': 'G',   # Ğ
})


def sanitize(text):
    """Replace letters the game font cannot draw with safe equivalents."""
    return text.translate(GLYPH_MAP)


MARKER = bytes.fromhex('ab ab ab ab 02 07 64 00')
TAG40 = struct.pack('<I', 0x40)
TAG0C = struct.pack('<I', 0x0C)
ZEROS8 = b'\0' * 8
EF12 = b'\xef' * 12


def plausible(text):
    """Reject binary garbage accidentally decoded as UTF-16."""
    for ch in text:
        o = ord(ch)
        if o in (9, 10, 13):
            continue
        if 0x20 <= o <= 0x7E:
            continue
        if 0xA0 <= o <= 0x24F:
            continue
        if 0x2010 <= o <= 0x203A:
            continue
        if o in (0x20AC, 0x2122):
            continue
        if 0x8C00 <= o <= 0x8C2F:
            continue  # game-private glyph codes (e.g. the (R) symbol)
        return False
    return True


def u32(buf, off):
    return struct.unpack_from('<I', buf, off)[0]


def put32(buf, off, value):
    struct.pack_into('<I', buf, off, value)


@dataclass
class Slot:
    start: int
    end: int
    length_field: int
    include_nul: bool

    @property
    def capacity(self):
        units = (self.end - self.start) // 2
        return units - 1 if self.include_nul else units

    def read(self, buf):
        n = u32(buf, self.length_field)
        visible = n - 1 if self.include_nul else n
        if visible < 0:
            return ''
        return buf[self.start:self.start + visible * 2].decode('utf-16le', errors='replace')

    def write(self, buf, text):
        if len(text) + (1 if self.include_nul else 0) > (self.end - self.start) // 2:
            return False
        raw = (text + ('\0' if self.include_nul else '')).encode('utf-16le')
        total = self.end - self.start
        buf[self.start:self.start + total] = raw + b'\xef' * (total - len(raw))
        put32(buf, self.length_field, len(text) + (1 if self.include_nul else 0))
        return True


@dataclass
class Record:
    offset: int
    end: int
    index: int
    key: str
    count: int
    slots: list = field(default_factory=list)


def find_records(buf):
    starts = [m.start() for m in re.finditer(re.escape(MARKER), buf)]
    records = []
    for i, s in enumerate(starts):
        end = starts[i + 1] if i + 1 < len(starts) else len(buf)
        if s + 48 > end:
            continue
        key = buf[s + 16:s + 48].split(b'\0')[0].decode('ascii', errors='replace')
        x = buf.find(TAG40, s + 48, end)
        if x < 0 or x + 16 > end:
            continue
        len1 = u32(buf, x + 4)
        count = u32(buf, x + 8)
        p1 = x + 16
        if len1 < 1 or p1 + len1 * 2 > end:
            continue

        rec = Record(offset=s, end=end, index=u32(buf, s + 8),
                     key=key, count=count)

        # Primary slot: from the 0x40 property to the next 0x70/0x90/... tag.
        y = -1
        pos = p1 + len1 * 2
        while pos + 0x30 <= end:
            t = u32(buf, pos)
            if (0x70 <= t <= 0xF0 and (t - 0x10) % 0x20 == 0
                    and buf[pos + 4:pos + 8] != b'\0\0\0\0'
                    and u32(buf, pos + 0x10) == 0x0C
                    and u32(buf, pos + 0x20) == t + 0x20):
                y = pos
                break
            pos += 1
        primary = Slot(start=p1, end=y if y >= 0 else p1 + len1 * 2,
                       length_field=x + 4, include_nul=True)
        if plausible(primary.read(buf)):
            rec.slots.append(primary)

        # Secondary slots: 0C 00 00 00 + 8 zero bytes + len + tag + 12 EF.
        pos = p1 + len1 * 2
        while True:
            z = buf.find(TAG0C, pos, end)
            if z < 0 or z + 0x30 > end:
                break
            if buf[z + 4:z + 0xC] == ZEROS8 and buf[z + 0x14:z + 0x20] == EF12:
                n = u32(buf, z + 0x0C)
                p2 = z + 0x20
                if 0 < n <= 512 and p2 + n * 2 <= end:
                    e2 = p2 + n * 2
                    while e2 < end and buf[e2] == 0xef:
                        e2 += 1
                    secondary = Slot(start=p2, end=e2,
                                     length_field=z + 0x0C, include_nul=False)
                    if plausible(secondary.read(buf)):
                        rec.slots.append(secondary)
                    pos = e2
                    continue
            pos = z + 4
        records.append(rec)
    return records


def read_strings(path):
    buf = bytearray(open(path, 'rb').read())
    return buf, find_records(buf)


def entries(buf, records):
    out = []
    for rec in records:
        for i, slot in enumerate(rec.slots):
            text = slot.read(buf)
            if text:
                out.append((rec, i, text))
    return out


def patch(buf, records, translations, stats=None, skip_longer=False):
    """Write translations into the file buffer.

    Answers are always passed through sanitize(); with skip_longer any
    translation that is longer than the original English text is left alone.
    """
    failures = []
    for rec in records:
        for i, slot in enumerate(rec.slots):
            english = slot.read(buf)
            if not english or english not in translations:
                continue
            turkish = sanitize(translations[english])
            if skip_longer and len(turkish) > len(english):
                if stats is not None:
                    stats['skipped'] = stats.get('skipped', 0) + 1
                continue
            if not slot.write(buf, turkish):
                failures.append((rec.key, i, english, turkish, slot.capacity))
            elif stats is not None:
                stats['patched'] += 1
    return failures
