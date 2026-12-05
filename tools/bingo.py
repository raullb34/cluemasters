"""Bingo navideño imprimible: 6 cartones 4x4 (SVG) + lista para cantar.

Uso: python tools/bingo.py static/images/bingo-navidad
"""
import random
import sys
from pathlib import Path

WORDS = ["Papá Noel", "Reno", "Estrella", "Turrón", "Belén", "Regalo", "Árbol", "Muñeco de nieve",
         "Villancico", "Campana", "Calcetín", "Vela", "Polvorón", "Reyes Magos", "Uvas", "Bola",
         "Galleta", "Nieve", "Trineo", "Elfo", "Roscón", "Lazo", "Chimenea", "Zambomba"]
RED, GREEN, INK = "#c62828", "#2e7d32", "#1b1b1b"
FONT = 'font-family="Arial, Helvetica, sans-serif"'


def text_lines(x, y, word, size):
    parts = word.split(" ")
    if len(word) > 9 and len(parts) > 1:
        mid = len(parts) // 2 if len(parts) > 2 else 1
        lines = [" ".join(parts[:mid]), " ".join(parts[mid:])]
    else:
        lines = [word]
    out = []
    y0 = y - (len(lines) - 1) * size * 0.55
    for i, l in enumerate(lines):
        out.append(f'<text x="{x}" y="{y0 + i * size * 1.1}" {FONT} font-size="{size}" font-weight="bold" '
                   f'fill="{INK}" text-anchor="middle" dominant-baseline="middle">{l}</text>')
    return "".join(out)


def card(num, words, ox, oy, cell=150):
    body = [f'<rect x="{ox}" y="{oy}" width="{4 * cell}" height="{4 * cell + 90}" rx="18" fill="#fff8ec" stroke="{RED}" stroke-width="5"/>',
            f'<text x="{ox + 2 * cell}" y="{oy + 55}" {FONT} font-size="40" font-weight="bold" fill="{RED}" text-anchor="middle">BINGO NAVIDEÑO · {num}</text>']
    for k, w in enumerate(words):
        r, c = divmod(k, 4)
        x, y = ox + c * cell, oy + 80 + r * cell
        body.append(f'<rect x="{x + 6}" y="{y + 6}" width="{cell - 12}" height="{cell - 12}" rx="10" fill="#fff" stroke="{GREEN}" stroke-width="3"/>')
        body.append(text_lines(x + cell / 2, y + cell / 2, w, 24))
    return "".join(body)


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(2412)
    cards = [rnd.sample(WORDS, 16) for _ in range(6)]
    W, H = 4 * 150 + 40, 2 * (4 * 150 + 90) + 60
    for p in range(3):
        body = [card(p * 2 + i + 1, cards[p * 2 + i], 20, 20 + i * (4 * 150 + 110)) for i in range(2)]
        (out / f"cartones-{p + 1}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<rect width="{W}" height="{H}" fill="#fff"/>{"".join(body)}</svg>\n', encoding="utf-8")
    # lista para cantar (fichas recortables)
    cols, cw, ch = 4, 160, 90
    rows = -(-len(WORDS) // cols)
    W2, H2 = cols * cw + 40, rows * ch + 110
    body = [f'<text x="{W2 / 2}" y="50" {FONT} font-size="32" font-weight="bold" fill="{RED}" text-anchor="middle">FICHAS PARA CANTAR (recortar)</text>']
    for k, w in enumerate(WORDS):
        r, c = divmod(k, cols)
        x, y = 20 + c * cw, 80 + r * ch
        body.append(f'<rect x="{x + 4}" y="{y + 4}" width="{cw - 8}" height="{ch - 8}" rx="10" fill="#fff" stroke="{RED}" stroke-width="2" stroke-dasharray="8 5"/>')
        body.append(text_lines(x + cw / 2, y + ch / 2, w, 20))
    (out / "fichas-para-cantar.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W2} {H2}" width="{W2}" height="{H2}">'
        f'<rect width="{W2}" height="{H2}" fill="#fff"/>{"".join(body)}</svg>\n', encoding="utf-8")
    print("ok: 6 cartones en 3 hojas + fichas")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
