"""Minimal KiCad schematic writer: pulls symbols from the system libraries and writes .kicad_sch (KiCad 7/8 text format)."""
import re, uuid, os

SYMDIR = "/usr/share/kicad/symbols"
NS = uuid.UUID("2b7e1516-28ae-4d2a-abf7-158809cf4f3c")
def uid(*k): return str(uuid.uuid5(NS, "|".join(map(str, k))))

def _extract(text, name):
    key = f'(symbol "{name}"'
    i = text.find(key)
    if i < 0:
        raise KeyError(name)
    d = 0; j = i
    while True:
        c = text[j]
        if c == '(': d += 1
        elif c == ')':
            d -= 1
            if d == 0: break
        j += 1
    return text[i:j + 1]

def load_symbol(lib, name):
    t = open(os.path.join(SYMDIR, lib + ".kicad_sym")).read()
    s = _extract(t, name)
    m = re.search(r'\(extends "([^"]+)"\)', s)
    if m:
        parent = _extract(t, m.group(1))
        # rename parent to child and drop child's own body except properties
        parent = parent.replace(f'(symbol "{m.group(1)}"', f'(symbol "{name}"', 1)
        parent = parent.replace(f'(symbol "{m.group(1)}_', f'(symbol "{name}_')
        s = parent
    # prefix lib name
    s = s.replace(f'(symbol "{name}"', f'(symbol "{lib}:{name}"', 1)
    return s

class Sch:
    def __init__(self, title, paper="A2"):
        self.title = title; self.paper = paper if paper != "A2" else "A1"
        self.libs = {}
        self.items = []
        self.n = 0
        self.placed = {}

    def sym(self, lib, name, ref, value, x, y, angle=0, footprint="", unit=1, fields=None, ref_at=None, val_at=None):
        key = f"{lib}:{name}"
        if key not in self.libs:
            self.libs[key] = load_symbol(lib, name)
        self.n += 1
        self.placed[ref] = (lib, name, angle, x, y)
        u = uid("sym", ref, x, y, self.n)
        extra = ""
        if fields:
            for k, v in fields.items():
                extra += f'\n    (property "{k}" "{v}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) hide))'
        pins = sorted(set(re.findall(r'\(number "([^"]+)"', self.libs[key])))
        pinlines = "".join(f'\n    (pin "{p}" (uuid "{uid("pin", ref, p, self.n)}"))' for p in pins)
        self.items.append(f'''  (symbol (lib_id "{key}") (at {x} {y} {angle}) (unit {unit})
    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{u}")
    (property "Reference" "{ref}" (at {(ref_at or (x + 2.54, y - 2.54))[0]} {(ref_at or (x + 2.54, y - 2.54))[1]} 0) (effects (font (size 1.27 1.27)) (justify left)))
    (property "Value" "{value}" (at {(val_at or (x + 2.54, y))[0]} {(val_at or (x + 2.54, y))[1]} 0) (effects (font (size 1.27 1.27)) (justify left)))
    (property "Footprint" "{footprint}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "" (at {x} {y} 0) (effects (font (size 1.27 1.27)) hide)){extra}
{pinlines}
    (instances (project "" (path "/" (reference "{ref}") (unit {unit}))))
  )''')

    def pin(self, ref, number):
        """Sheet coordinates of a pin's connection point (symbol rotation: KiCad angle is CCW on screen)."""
        import math
        lib, name, angle, x, y = self.placed[ref]
        from pins import pins
        for num, nm, px, py, a in pins(lib, name):
            if num == str(number):
                r = math.radians(angle); c = round(math.cos(r)); sn = round(math.sin(r))
                rx = px * c - py * sn
                ry = px * sn + py * c
                return (round(x + rx, 4), round(y - ry, 4))
        raise KeyError((ref, number))

    def vbus(self, x, y_start, taps, y_end=None):
        pts = [y_start] + sorted(taps) + ([y_end] if y_end is not None else [])
        for a, b in zip(pts, pts[1:]):
            if abs(a - b) > 1e-6:
                self.wire(x, a, x, b)

    def wire(self, x1, y1, x2, y2):
        self.n += 1
        self.items.append(f'  (wire (pts (xy {x1} {y1}) (xy {x2} {y2})) (stroke (width 0) (type solid)) (uuid "{uid("w", self.n)}"))')

    def bus(self, y, x_start, taps, x_end=None):
        """Horizontal bus split into segments that END at each tap x (KiCad connects T-junctions here only at segment ends)."""
        pts = [x_start] + sorted(taps) + ([x_end] if x_end is not None else [])
        for a, b in zip(pts, pts[1:]):
            if abs(a - b) > 1e-6:
                self.wire(a, y, b, y)

    def label(self, text, x, y, angle=0, glob=True):
        self.n += 1
        if glob:
            self.items.append(f'  (global_label "{text}" (shape passive) (at {x} {y} {angle}) (effects (font (size 1.27 1.27)) (justify left)) (uuid "{uid("l", self.n)}"))')
        else:
            self.items.append(f'  (label "{text}" (at {x} {y} {angle}) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{uid("l", self.n)}"))')

    def text(self, t, x, y, size=1.5):
        self.n += 1
        t = t.replace('"', "'")
        self.items.append(f'  (text "{t}" (at {x} {y} 0) (effects (font (size {size} {size})) (justify left)) (uuid "{uid("t", self.n)}"))')

    def rect(self, x1, y1, x2, y2):
        self.n += 1
        self.items.append(f'  (rectangle (start {x1} {y1}) (end {x2} {y2}) (stroke (width 0.2) (type dash)) (fill (type none)) (uuid "{uid("r", self.n)}"))')

    def nc(self, x, y):
        self.n += 1
        self.items.append(f'  (no_connect (at {x} {y}) (uuid "{uid("nc", self.n)}"))')

    def junction(self, x, y):
        self.n += 1
        self.items.append(f'  (junction (at {x} {y}) (diameter 0) (color 0 0 0 0) (uuid "{uid("j", self.n)}"))')

    def dumps(self):
        libs = "\n".join(self.libs.values())
        return f'''(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{uid("root", self.title)}")
  (paper "{self.paper}")
  (title_block (title "{self.title}") (company "Unit-1"))
  (lib_symbols
{libs}
  )
{chr(10).join(self.items)}
  (sheet_instances (path "/" (page "1")))
)
'''
