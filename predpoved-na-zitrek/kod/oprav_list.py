"""List 1904-11-20 je u zdroje useknutý: poslední ze čtyř vrstev obrázku (jen nejjemnější doostření) končí 945 578 nulami.
Vynechá poslední vrstvu, tři celé vrstvy nechá beze změny. Vadný originál zůstává v data/plny/vadny. Dál list zpracuje nezměněný priprava.py."""
import pathlib, struct
P = pathlib.Path(__file__).resolve().parent.parent / "data/plny"; f = P / "listy/19041120.djvu"; o = P / "vadny/19041120.djvu"
o.parent.mkdir(exist_ok=True)
if not o.exists(): f.rename(o)
b = o.read_bytes(); assert len(b) == 2318929 and b[:4] == b"AT&T" and b[12:16] == b"DJVU"; p, c = 16, []
while p < len(b): n = struct.unpack(">I", b[p+4:p+8])[0]; c.append(b[p:p+8+n+(n & 1)]); p += 8 + n + (n & 1)
assert [x[:4] for x in c] == [b"INFO"] + [b"BG44"] * 4 and len(c[4]) - len(c[4].rstrip(b"\0")) > 900000
t = b"DJVU" + b"".join(c[:4]); f.write_bytes(b"AT&TFORM" + struct.pack(">I", len(t)) + t); print("uloženo", f, len(t) + 12)
