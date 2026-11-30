"""Fold repeated row formulas into one shared formula per column.

Each position is one row, and most formulas differ only by that row. Excel and
LibreOffice adjust a shared formula the same way. The sheet then stores the
formula text once, which is what keeps another layer under the 100 MiB limit.
"""
import re
import zipfile
from xml.sax.saxutils import unescape

# A cell ref, not the tail of a name such as Layer1.
REF = re.compile(
    r"(?<![A-Za-z0-9_.])"
    r"(?P<sheet>(?:'(?:[^']|'')*'!)|(?:[A-Za-z_][A-Za-z0-9_.]*!))?"
    r"(?P<acol>\$?)(?P<col>[A-Z]{1,3})(?P<arow>\$?)(?P<row>\d+)"
    r"(?![A-Za-z0-9_])"
)
CELL = re.compile(rb'<c r="([A-Z]+)(\d+)"([^>]*)>(<f>)([^<]*)(</f>)')
# A constant cell. Formula cells keep their full cached value.
CONST = re.compile(rb'(<c\b[^>]*>)<v>(-?\d+\.\d+)</v></c>')


def shift_formula(formula, delta):
    """Move relative rows by delta. Absolute rows and defined names stay put."""
    if delta == 0:
        return formula

    def repl(m):
        if m.group('arow') == '$':
            return m.group(0)
        row = int(m.group('row')) + delta
        return f"{m.group('sheet') or ''}{m.group('acol')}{m.group('col')}{row}"

    if '"' not in formula:
        return REF.sub(repl, formula)
    parts = []
    i = 0
    while i < len(formula):
        if formula[i] == '"':
            j = i + 1
            while j < len(formula):
                if formula[j] == '"':
                    if j + 1 < len(formula) and formula[j + 1] == '"':
                        j += 2
                        continue
                    j += 1
                    break
                j += 1
            parts.append(formula[i:j])
            i = j
            continue
        m = REF.match(formula, i)
        if not m:
            parts.append(formula[i])
            i += 1
            continue
        parts.append(repl(m))
        i = m.end()
    return ''.join(parts)


def _plain(text):
    return unescape(text)


def share_sheet(xml):
    """Return xml with vertical formula runs stored as shared formulas, and how many followers were folded."""
    matches = list(CELL.finditer(xml))
    if not matches:
        return xml, 0
    by_col = {}
    for i, m in enumerate(matches):
        by_col.setdefault(m.group(1), []).append(i)
    new_f = {}
    folded = 0
    si = 0
    for idxs in by_col.values():
        idxs.sort(key=lambda i: int(matches[i].group(2)))
        k = 0
        while k < len(idxs):
            start = k
            base_row = int(matches[idxs[k]].group(2))
            base = _plain(matches[idxs[k]].group(5).decode())
            k += 1
            while k < len(idxs):
                row = int(matches[idxs[k]].group(2))
                if row != base_row + (k - start):
                    break
                actual = _plain(matches[idxs[k]].group(5).decode())
                if actual != shift_formula(base, row - base_row):
                    break
                k += 1
            if k - start < 2:
                continue
            end_row = int(matches[idxs[k - 1]].group(2))
            col = matches[idxs[start]].group(1).decode()
            master = matches[idxs[start]].group(5).decode()
            ref = f'{col}{base_row}:{col}{end_row}'
            new_f[idxs[start]] = f'<f t="shared" ref="{ref}" si="{si}">{master}</f>'.encode()
            follower = f'<f t="shared" si="{si}"/>'.encode()
            for j in range(start + 1, k):
                new_f[idxs[j]] = follower
                folded += 1
            si += 1
    if not new_f:
        return xml, 0
    out = []
    pos = 0
    for i, m in enumerate(matches):
        if i not in new_f:
            continue
        out.append(xml[pos:m.start(4)])
        out.append(new_f[i])
        pos = m.end(6)
    out.append(xml[pos:])
    return b''.join(out), folded


def _short_decimal(raw):
    """Seven significant digits. Spreadsheet math keeps about fifteen, and the check allows 0.0001."""
    number = float(raw)
    text = format(number, '.7g')
    if 'e' in text or 'E' in text:
        text = format(number, '.7e')
    return text.encode()


def round_constants(xml):
    """Shorten stored weight digits. A cell that holds a formula is left unchanged."""
    def repl(m):
        return m.group(1) + b'<v>' + _short_decimal(m.group(2).decode()) + b'</v></c>'
    return CONST.sub(repl, xml)


# A style on a weight cell repeats on every number. The search screen has no bare values.
VALUE_CELL = re.compile(rb'<c r="[A-Z]+\d+"( s="\d+")(?![^>]*><f)')


def strip_value_styles(xml):
    """Drop the style attribute from number cells. Formula cells keep their style."""
    return VALUE_CELL.sub(lambda m: m.group(0).replace(m.group(1), b'', 1), xml)


def compact_workbook(src, dest):
    """Write a copy of an xlsx whose worksheet formulas are shared down each column."""
    folded = 0
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dest, 'w', compression=zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            data = zin.read(info.filename)
            if info.filename.startswith('xl/worksheets/sheet') and info.filename.endswith('.xml'):
                data, n = share_sheet(data)
                data = round_constants(data)
                data = strip_value_styles(data)
                folded += n
            zout.writestr(info, data)
    return folded
