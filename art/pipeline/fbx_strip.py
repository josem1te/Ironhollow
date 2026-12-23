"""Drop the embedded texture images from a binary FBX (Meshy's textured exports are ~50 MB, nearly all of it PNGs).
Usage: python fbx_strip.py in.fbx out.fbx
Rewrites the node tree with every Video > Content blob emptied; mesh, skeleton, weights and animation are untouched."""
import struct, sys


def main(src, dst):
    d = open(src, 'rb').read()
    assert d[:18] == b'Kaydara FBX Binary', 'not a binary FBX'
    ver = struct.unpack_from('<I', d, 23)[0]
    big = ver >= 7500
    fmt, hl = ('<QQQB', 25) if big else ('<IIIB', 13)
    dropped = 0

    def copy(pos, base):
        """Return (bytes of the node at pos when placed at offset base, end offset in the source); None for the null record."""
        nonlocal dropped
        end, np, pl, nl = struct.unpack_from(fmt, d, pos)
        if end == 0:
            return None, pos + hl
        name = d[pos + hl:pos + hl + nl]
        p = pos + hl + nl
        props = d[p:p + pl]
        if name == b'Content' and np == 1 and props[:1] == b'R' and pl > 1024:
            dropped += pl
            props = b'R' + struct.pack('<I', 0)
        out = bytearray(name + props)
        q = p + pl
        while q < end:
            kid, q = copy(q, base + hl + len(out))
            out += bytes(hl) if kid is None else kid
        head = struct.pack(fmt, base + hl + len(out), np, len(props), nl)
        return head + bytes(out), end

    out = bytearray(d[:27])
    pos = 27
    while True:
        node, pos = copy(pos, len(out))
        if node is None:
            out += bytes(hl)
            break
        out += node
    out += d[pos:]
    open(dst, 'wb').write(out)
    print(f'{len(d)//1024} KB -> {len(out)//1024} KB (dropped {dropped//1024} KB of images)')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
