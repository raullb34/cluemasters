"""Puzles de lógica criminal (estilo «murdoku») con solución única comprobada.

Reglas del juego:
- El plano es una cuadrícula dividida en habitaciones.
- En cada fila y en cada columna hay exactamente una persona (sospechosos y víctima).
- Nadie puede estar en una casilla con un mueble alto (mesa, estantería, planta, árbol...).
  Sí se puede estar en sillas, sofás y camas.
- El culpable es el único sospechoso que estaba en la misma habitación que la víctima.

Uso: python tools/crimen.py static/images/crimen-logica   -> SVG + puzles.json
"""
import itertools
import json
import random
import sys
from pathlib import Path

# objeto: (emoji, nombre con artículo, se puede estar encima, verbo si se puede)
OBJ = {
    "silla": ("🪑", "una silla", True, "sentad{g} en una silla"),
    "sofa": ("🛋️", "el sofá", True, "sentad{g} en el sofá"),
    "cama": ("🛏️", "la cama", True, "tumbad{g} en la cama"),
    "planta": ("🪴", "una planta", False, None),
    "mesa": ("🍽️", "la mesa", False, None),
    "estanteria": ("📚", "la estantería", False, None),
    "piano": ("🎹", "el piano", False, None),
    "arbol": ("🎄", "el árbol de Navidad", False, None),
    "chimenea": ("🔥", "la chimenea", False, None),
    "fogon": ("🍳", "los fogones", False, None),
    "banera": ("🛁", "la bañera", False, None),
    "coche": ("🚗", "el coche", True, "sentad{g} en el coche"),
    "regalo": ("🎁", "los regalos", True, "junto a los regalos, sentad{g} en el suelo"),
}

COLORS = ["#fde2e4", "#e2f0cb", "#cde7f0", "#fff1c1", "#e8dff5", "#ffd8be"]


PUZZLES = [
    {
        "id": "facil", "titulo": "Muerte en la casa de campo", "nivel": "Fácil", "seed": 11,
        "plano": ["AABB",
                  "ACBB",
                  "CCDD",
                  "CCDD"],
        "rooms": {"A": "el salón", "B": "la cocina", "C": "el dormitorio", "D": "el jardín"},
        "objetos": {(0, 0): "sofa", (1, 0): "planta", (0, 3): "fogon", (1, 2): "silla",
                    (2, 0): "cama", (3, 1): "estanteria", (2, 3): "planta", (3, 2): "silla"},
        "victima": ("el señor Blanco", "o", "🧓"),
        "sospechosos": [("Ana", "a", "👩"), ("Bruno", "o", "🧔"), ("Carla", "a", "👩‍🦰")],
    },
    {
        "id": "medio", "titulo": "Asesinato en el hotel Miramar", "nivel": "Medio", "seed": 23,
        "plano": ["AABBB",
                  "AACCB",
                  "DDCCE",
                  "DDCEE",
                  "DDEEE"],
        "rooms": {"A": "la recepción", "B": "el bar", "C": "la biblioteca", "D": "el comedor", "E": "el jardín"},
        "objetos": {(0, 0): "silla", (1, 1): "planta", (0, 3): "silla", (1, 4): "estanteria",
                    (1, 2): "estanteria", (2, 3): "sofa", (2, 0): "mesa", (3, 1): "silla",
                    (4, 0): "silla", (3, 4): "planta", (4, 3): "silla", (2, 4): "silla"},
        "victima": ("la condesa Ruiz", "a", "👸"),
        "sospechosos": [("el chef Dimas", "o", "👨‍🍳"), ("Elena", "a", "👩‍🦰"), ("el doctor Fuentes", "o", "👨‍⚕️"),
                        ("Gloria", "a", "👩‍🦳")],
    },
    {
        "id": "dificil", "titulo": "El misterio de la mansión Valcárcel", "nivel": "Difícil", "seed": 37,
        "plano": ["AAABBB",
                  "AAABBB",
                  "CCDDBB",
                  "CCDDEE",
                  "FFDDEE",
                  "FFFEEE"],
        "rooms": {"A": "la biblioteca", "B": "el salón de baile", "C": "la cocina", "D": "el despacho",
                  "E": "el invernadero", "F": "el garaje"},
        "objetos": {(0, 0): "estanteria", (1, 1): "silla", (0, 4): "piano", (1, 5): "sofa",
                    (2, 0): "fogon", (3, 1): "silla", (2, 3): "mesa", (3, 2): "silla",
                    (3, 5): "planta", (4, 4): "silla", (5, 0): "coche", (4, 1): "estanteria",
                    (5, 4): "planta", (2, 5): "silla"},
        "victima": ("Lord Valcárcel", "o", "🧔"),
        "sospechosos": [("la cocinera Irene", "a", "👩‍🍳"), ("el mayordomo Julián", "o", "🤵"),
                        ("la sobrina Lola", "a", "👧"), ("el jardinero Marcos", "o", "👨‍🌾"),
                        ("la señora Nieves", "a", "👵")],
    },
    {
        "id": "navidad", "titulo": "¿Quién se comió el turrón de la abuela?", "nivel": "Navidad (fácil-medio)", "seed": 5,
        "plano": ["AAABB",
                  "AAABB",
                  "CCDDB",
                  "CCDDE",
                  "CCDEE"],
        "rooms": {"A": "el salón", "B": "la cocina", "C": "el comedor", "D": "el recibidor", "E": "la terraza"},
        "objetos": {(0, 0): "arbol", (1, 0): "regalo", (0, 2): "sofa", (1, 2): "chimenea",
                    (0, 4): "fogon", (2, 4): "silla", (2, 0): "mesa", (3, 1): "silla",
                    (4, 0): "silla", (3, 2): "planta", (4, 4): "planta", (3, 4): "silla"},
        "victima": ("el turrón", "o", "🍫"),
        "sospechosos": [("el primo Hugo", "o", "👦"), ("la tía Pili", "a", "👩‍🦱"), ("el abuelo Paco", "o", "👴"),
                        ("la prima Rocío", "a", "👱‍♀️")],
    },
]


def setup(pz):
    n = len(pz["plano"])
    room = {(r, c): pz["plano"][r][c] for r in range(n) for c in range(n)}
    obj = pz["objetos"]
    blocked = {k for k, v in obj.items() if not OBJ[v][2]}
    people = [pz["victima"]] + pz["sospechosos"]
    return n, room, obj, blocked, people


def placements(n, room, blocked):
    """Todas las colocaciones válidas: persona i en (fila, columna)."""
    out = []
    for rows in itertools.permutations(range(n)):
        for cols in itertools.permutations(range(n)):
            cells = list(zip(rows, cols))
            if any(c in blocked for c in cells):
                continue
            vr = room[cells[0]]
            if sum(1 for c in cells[1:] if room[c] == vr) != 1:
                continue
            out.append(tuple(cells))
    return out


def neighbors(cell, n):
    r, c = cell
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if 0 <= r + dr < n and 0 <= c + dc < n:
            yield (r + dr, c + dc)


def candidate_clues(pz, n, room, obj, people, sol):
    rooms = pz["rooms"]
    out = []
    corners = {(0, 0), (0, n - 1), (n - 1, 0), (n - 1, n - 1)}
    objnames = sorted(set(obj.values()))
    for i, (name, g, _) in enumerate(people):
        cap = name[0].upper() + name[1:]
        cell = sol[i]
        out.append((f"{cap} estaba en {rooms[room[cell]]}.", ("room", i, room[cell])))
        for rk, rn in rooms.items():
            if rk != room[cell]:
                out.append((f"{cap} no estaba en {rn}.", ("noroom", i, rk)))
        o = obj.get(cell)
        if o and OBJ[o][2]:
            out.append((f"{cap} estaba {OBJ[o][3].format(g=g)}.", ("on", i, o)))
        for on in objnames:
            if any(obj.get(nb) == on for nb in neighbors(cell, n)) and not (obj.get(cell) == on):
                out.append((f"{cap} estaba justo al lado de {OBJ[on][1]}.".replace(" de el ", " del "), ("adj", i, on)))
        if cell in corners:
            out.append((f"{cap} estaba en una esquina de la casa.", ("corner", i)))
        alone = sum(1 for c in sol if room[c] == room[cell]) == 1
        if alone and i != 0:
            out.append((f"{cap} estaba sol{g} en su habitación.", ("alone", i)))
        for j, (n2, g2, _) in enumerate(people):
            if j != i:
                if cell[1] < sol[j][1]:
                    out.append((f"En el plano, {name} estaba más a la izquierda que {n2}.", ("left", i, j)))
                if cell[0] < sol[j][0]:
                    out.append((f"En el plano, {name} estaba más arriba que {n2}.", ("above", i, j)))
    return out


def holds(clue, cells, n, room, obj):
    t = clue[0]
    if t == "room":
        return room[cells[clue[1]]] == clue[2]
    if t == "noroom":
        return room[cells[clue[1]]] != clue[2]
    if t == "on":
        return obj.get(cells[clue[1]]) == clue[2]
    if t == "adj":
        c = cells[clue[1]]
        return obj.get(c) != clue[2] and any(obj.get(nb) == clue[2] for nb in neighbors(c, n))
    if t == "corner":
        return cells[clue[1]] in {(0, 0), (0, n - 1), (n - 1, 0), (n - 1, n - 1)}
    if t == "alone":
        r = room[cells[clue[1]]]
        return sum(1 for c in cells if room[c] == r) == 1
    if t == "left":
        return cells[clue[1]][1] < cells[clue[2]][1]
    if t == "above":
        return cells[clue[1]][0] < cells[clue[2]][0]
    raise ValueError(t)


def make(pz):
    n, room, obj, blocked, people = setup(pz)
    allp = placements(n, room, blocked)
    rnd = random.Random(pz["seed"])
    sol = rnd.choice(allp)
    cands = candidate_clues(pz, n, room, obj, people, sol)
    # prefer flavourful clues: penalise "noroom" and relative-position ones a bit
    weight = {"room": 1.0, "on": 0.8, "adj": 0.8, "corner": 1.0, "alone": 1.0, "noroom": 1.3, "left": 1.2, "above": 1.2}
    rnd.shuffle(cands)
    chosen, remaining = [], allp
    # una pista por persona (menos en difícil), para que se pueda empezar por cualquier lado
    if pz["id"] != "dificil":
        for i in range(len(people)):
            mine = [c for c in cands if c[1][1] == i and c[1][0] in ("room", "on", "adj", "corner", "alone")]
            if mine and not any(c[1][1] == i for c in chosen):
                c = min(mine, key=lambda c: len([p for p in remaining if holds(c[1], p, n, room, obj)]))
                chosen.append(c)
                cands.remove(c)
                remaining = [p for p in remaining if holds(c[1], p, n, room, obj)]
    while len(remaining) > 1:
        best = min(cands, key=lambda c: len([p for p in remaining if holds(c[1], p, n, room, obj)]) * weight[c[1][0]])
        chosen.append(best)
        cands.remove(best)
        remaining = [p for p in remaining if holds(best[1], p, n, room, obj)]
    # remove redundant clues
    for c in (list(chosen) if pz["id"] == "dificil" else []):
        rest = [x for x in chosen if x is not c]
        if len([p for p in allp if all(holds(x[1], p, n, room, obj) for x in rest)]) == 1:
            chosen = rest
    assert len([p for p in allp if all(holds(x[1], p, n, room, obj) for x in chosen)]) == 1
    # order: by person, victim last
    chosen.sort(key=lambda c: (c[1][1] == 0, c[1][1]))
    vr = room[sol[0]]
    culprit = next(i for i in range(1, len(people)) if room[sol[i]] == vr)
    return sol, [c[0] for c in chosen], culprit


def svg(pz, sol=None):
    n, room, obj, blocked, people = setup(pz)
    cell, pad, top = 100, 30, 70
    W = n * cell + 2 * pad
    ncol = 2 if n >= 5 else 1
    leg_h = 40 * ((len(people) + ncol - 1) // ncol) + 40
    H = top + n * cell + pad + leg_h
    keys = sorted(pz["rooms"])
    col = {k: COLORS[i % len(COLORS)] for i, k in enumerate(keys)}
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Arial, Helvetica, sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#fff"/>',
         f'<text x="{W / 2}" y="45" font-size="{min(28, int(W * 1.7 / len(("SOLUCIÓN · " if sol else "") + pz["titulo"])))}" font-weight="bold" fill="#8b1a1a" text-anchor="middle">{"SOLUCIÓN · " if sol else ""}{pz["titulo"]}</text>']
    for r in range(n):
        for c in range(n):
            x, y = pad + c * cell, top + r * cell
            s.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{col[room[(r, c)]]}" stroke="#bbb" stroke-width="1"/>')
            o = obj.get((r, c))
            if o:
                big = sol is None or (r, c) not in sol
                s.append(f'<text x="{x + (cell / 2 if big else 22)}" y="{y + (cell / 2 + 16 if big else 28)}" font-size="{44 if big else 22}" text-anchor="middle">{OBJ[o][0]}</text>')
    # room borders
    for r in range(n):
        for c in range(n):
            x, y = pad + c * cell, top + r * cell
            if c + 1 < n and room[(r, c)] != room[(r, c + 1)]:
                s.append(f'<line x1="{x + cell}" y1="{y}" x2="{x + cell}" y2="{y + cell}" stroke="#222" stroke-width="5"/>')
            if r + 1 < n and room[(r, c)] != room[(r + 1, c)]:
                s.append(f'<line x1="{x}" y1="{y + cell}" x2="{x + cell}" y2="{y + cell}" stroke="#222" stroke-width="5"/>')
    s.append(f'<rect x="{pad}" y="{top}" width="{n * cell}" height="{n * cell}" fill="none" stroke="#222" stroke-width="6"/>')
    # room labels (first cell of each room)
    seen = set()
    for r in range(n):
        for c in range(n):
            k = room[(r, c)]
            if k not in seen:
                seen.add(k)
                label = pz["rooms"][k].split(" ", 1)[1].upper()
                s.append(f'<text x="{pad + c * cell + 6}" y="{top + r * cell + 16}" font-size="13" font-weight="bold" fill="#555">{label}</text>')
    if sol:
        for i, (name, g, emo) in enumerate(people):
            r, c = sol[i]
            x, y = pad + c * cell, top + r * cell
            ring = "#c62828" if i == 0 else "#1b1b1b"
            s.append(f'<circle cx="{x + cell / 2}" cy="{y + cell / 2}" r="30" fill="#fff" stroke="{ring}" stroke-width="4"/>')
            s.append(f'<text x="{x + cell / 2}" y="{y + cell / 2 + 14}" font-size="34" text-anchor="middle">{emo}</text>')
            short = name.split(" ")[-1]
            s.append(f'<text x="{x + cell / 2}" y="{y + cell - 3}" font-size="12" font-weight="bold" fill="{ring}" text-anchor="middle">{short}</text>')
    # legend
    ly = top + n * cell + pad + 10
    s.append(f'<text x="{pad}" y="{ly + 10}" font-size="17" font-weight="bold" fill="#8b1a1a">Víctima y sospechosos</text>')
    for i, (name, g, emo) in enumerate(people):
        x = pad + (i % ncol) * (W - 2 * pad) / 2
        y = ly + 45 + (i // ncol) * 40
        tag = " (víctima)" if i == 0 else ""
        nm = name[0].upper() + name[1:]
        s.append(f'<text x="{x}" y="{y}" font-size="26">{emo}</text><text x="{x + 38}" y="{y - 4}" font-size="17">{nm}{tag}</text>')
    s.append("</svg>\n")
    return "".join(s)


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    data = []
    for pz in PUZZLES:
        sol, clues, culprit = make(pz)
        (out / f"{pz['id']}.svg").write_text(svg(pz), encoding="utf-8")
        (out / f"{pz['id']}-solucion.svg").write_text(svg(pz, sol), encoding="utf-8")
        people = [pz["victima"]] + pz["sospechosos"]
        cname = people[culprit][0]
        data.append({"id": pz["id"], "titulo": pz["titulo"], "nivel": pz["nivel"], "pistas": clues,
                     "culpable": cname[0].upper() + cname[1:],
                     "posiciones": {people[i][0]: [sol[i][0] + 1, sol[i][1] + 1] for i in range(len(people))}})
        print(f"\n## {pz['titulo']} ({pz['nivel']}) · culpable: {cname}")
        for c in clues:
            print(" -", c)
    (out / "puzles.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
