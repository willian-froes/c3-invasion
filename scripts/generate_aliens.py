"""Gera os aliens low poly sem dependências: python3 scripts/generate_aliens.py.

Geometria original inspirada na silhueta dos invasores de Galaxian.
Frente em +Z, dimensões em metros, materiais foscos e normais por face.
"""

import json
import math
from pathlib import Path
import struct


PALETTES = {
    'red': ('#ef5545', '#96354a'),
    'green': ('#58c86c', '#28765d'),
    'blue': ('#5799ed', '#384a92'),
}
PARTS = [[] for _ in range(5)]


def subtract(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2],
            a[0]*b[1] - a[1]*b[0])


def panel(outline, material, front=0.12, back=-0.16, ridge=0.12):
    """Peça convexa com relevo e faces triangulares, sem suavização."""
    count = len(outline)
    cx, cy = (sum(p[axis] for p in outline) / count for axis in (0, 1))
    points = [(x, y, front) for x, y in outline]
    points += [(x, y, back) for x, y in outline]
    points += [(cx, cy, front + ridge), (cx, cy, back - ridge / 2)]
    center = (cx, cy, (front + back) / 2)
    for i in range(count):
        j = (i + 1) % count
        for indices in ((i, j, 2*count), (i+count, 2*count+1, j+count),
                        (i, i+count, j), (j, i+count, j+count)):
            a, b, c = (points[index] for index in indices)
            normal = cross(subtract(b, a), subtract(c, a))
            if sum(n*d for n, d in zip(normal, subtract(a, center))) < 0:
                b, c = c, b
                normal = tuple(-n for n in normal)
            length = math.sqrt(sum(n*n for n in normal))
            normal = tuple(n / length for n in normal)
            PARTS[material].append(((a, b, c), normal))


def build_geometry():
    # Carapaça em losango e abdômen pontudo.
    panel([(-.40, .26), (-.28, .44), (.28, .44), (.40, .26),
           (.32, -.30), (0, -.60), (-.32, -.30)], 0, ridge=.30)
    panel([(-.19, -.20), (0, -.13), (.19, -.20), (0, -.50)], 1,
          front=.39, back=.25, ridge=.07)

    for side in (-1, 1):
        def mirrored(points):
            return [(x * side, y) for x, y in points]

        # Braços abertos e garras erguidas: silhueta de inseto de arcade.
        panel(mirrored([(.30, .23), (.54, .33), (1.08, .27),
                        (1.09, .04), (.53, -.07), (.32, .02)]), 0)
        panel(mirrored([(.98, .13), (1.09, .64), (1.25, .69),
                        (1.23, .11), (1.09, -.02)]), 0, ridge=.08)
        panel(mirrored([(1.09, .47), (1.25, .69), (1.23, .36)]), 2,
              front=.27, back=-.24, ridge=.02)

        # Antenas e patas traseiras com pontas claras.
        panel(mirrored([(.16, .35), (.20, .86), (.34, .90),
                        (.35, .38)]), 0, front=.06, ridge=.06)
        panel(mirrored([(.21, .74), (.20, .86), (.34, .90),
                        (.34, .73)]), 2, front=.17, back=-.19, ridge=.02)
        panel(mirrored([(.27, -.20), (.60, -.24), (.88, -.54),
                        (.69, -.64), (.43, -.43), (.25, -.44)]), 1)
        panel(mirrored([(.67, -.50), (.88, -.54), (.89, -.78),
                        (.75, -.74)]), 2, front=.27, back=-.24, ridge=.02)

        # Olhos angulares: cavidade escura e íris âmbar.
        panel(mirrored([(.06, .29), (.30, .34), (.32, .12),
                        (.08, .10)]), 3, front=.39, back=.29, ridge=.015)
        panel(mirrored([(.11, .25), (.26, .28), (.27, .15),
                        (.12, .14)]), 4, front=.425, back=.40, ridge=0)

    panel([(-.09, -.04), (.09, -.04), (.07, -.12), (-.07, -.12)], 3,
          front=.44, back=.39, ridge=0)


def linear_color(value):
    channels = [int(value[i:i+2], 16) / 255 for i in (1, 3, 5)]
    return [c / 12.92 if c <= .04045 else ((c + .055) / 1.055)**2.4
            for c in channels]


def export_glb(color, palette):
    colors = [*palette, '#e9b950', '#20283c', '#fff19a']
    materials = []
    for index, hex_color in enumerate(colors):
        rgb = linear_color(hex_color)
        material = {
            'name': ('Carapace', 'Legs', 'Claw tips', 'Eye sockets', 'Eyes')[index],
            'pbrMetallicRoughness': {
                'baseColorFactor': [*rgb, 1],
                'metallicFactor': 0,
                'roughnessFactor': .9,
            },
        }
        if index == 4:
            material['emissiveFactor'] = [c * .35 for c in rgb]
        materials.append(material)

    binary = bytearray()
    views, accessors, primitives = [], [], []

    def attribute(values):
        start = len(binary)
        for value in values:
            binary.extend(struct.pack('<3f', *value))
        views.append({'buffer': 0, 'byteOffset': start,
                      'byteLength': len(binary) - start, 'target': 34962})
        accessors.append({'bufferView': len(views)-1, 'componentType': 5126,
                          'count': len(values), 'type': 'VEC3',
                          'min': [min(v[i] for v in values) for i in range(3)],
                          'max': [max(v[i] for v in values) for i in range(3)]})
        return len(accessors)-1

    for material, triangles in enumerate(PARTS):
        positions = [p for vertices, _ in triangles for p in vertices]
        normals = [normal for _, normal in triangles for _ in range(3)]
        primitives.append({'attributes': {'POSITION': attribute(positions),
                                           'NORMAL': attribute(normals)},
                           'material': material})

    gltf = {
        'asset': {'version': '2.0', 'generator': 'C3 Invasion low-poly alien'},
        'scene': 0, 'scenes': [{'nodes': [0]}],
        'nodes': [{'name': f'Alien {color}', 'mesh': 0}],
        'meshes': [{'name': 'Alien', 'primitives': primitives}],
        'materials': materials, 'accessors': accessors, 'bufferViews': views,
        'buffers': [{'byteLength': len(binary)}],
    }
    document = json.dumps(gltf, separators=(',', ':')).encode()
    document += b' ' * (-len(document) % 4)
    length = 12 + 8 + len(document) + 8 + len(binary)
    output = struct.pack('<III', 0x46546C67, 2, length)
    output += struct.pack('<II', len(document), 0x4E4F534A) + document
    output += struct.pack('<II', len(binary), 0x004E4942) + binary
    path = Path(__file__).resolve().parents[1] / 'assets' / f'alien-{color}.glb'
    path.write_bytes(output)
    print(f'{path.name}: {sum(len(part) for part in PARTS)} triângulos, {len(output)} bytes')


if __name__ == '__main__':
    build_geometry()
    for color, palette in PALETTES.items():
        export_glb(color, palette)
