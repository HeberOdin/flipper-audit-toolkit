"""
subghz/compare_sub.py
Compara dos archivos .sub del Flipper Zero y muestra las diferencias.
Útil para comparar señales de distintos botones (abrir vs cerrar)
y detectar qué bits cambian entre comandos.

Uso:
    python subghz/compare_sub.py abrir.sub cerrar.sub
    python subghz/compare_sub.py abrir.sub cerrar.sub --boundary 420
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.signal import (
    parse_sub_file, extract_clean_blocks, decode_bits,
    find_boundary, bits_to_hex
)
from collections import Counter


def get_clean_code(filepath, boundary=None):
    meta, pulses = parse_sub_file(filepath)
    blocks = extract_clean_blocks(pulses)
    if not blocks:
        return None, None
    all_data = [p for b in blocks for p in b]
    b = boundary or find_boundary(all_data)
    decoded = [decode_bits(block, b) for block in blocks]
    code = Counter(decoded).most_common(1)[0][0]
    return code, b


def compare_bits(bits1, bits2):
    """Compara dos strings de bits y devuelve posiciones diferentes."""
    minlen = min(len(bits1), len(bits2))
    diffs = []
    for i in range(minlen):
        if bits1[i] != bits2[i]:
            diffs.append(i)
    return diffs


def print_comparison(bits1, bits2, name1, name2):
    """Imprime comparación visual bit a bit."""
    minlen = min(len(bits1), len(bits2))
    diffs = compare_bits(bits1, bits2)

    print(f"\n  {'Pos':<6} {name1:<14} {name2:<14} {'Estado'}")
    print(f"  {'─'*45}")

    for i in range(0, minlen, 8):
        byte1 = bits1[i:i+8]
        byte2 = bits2[i:i+8]
        byte_num = i // 8 + 1
        diff_in_byte = any(j in diffs for j in range(i, min(i+8, minlen)))
        estado = '← DIFERENTE' if diff_in_byte else '✓ igual'
        print(f"  Byte {byte_num:<2} {byte1:<14} {byte2:<14} {estado}")


def main():
    parser = argparse.ArgumentParser(
        description='Compara dos archivos .sub del Flipper Zero'
    )
    parser.add_argument('file1', help='Primer archivo .sub')
    parser.add_argument('file2', help='Segundo archivo .sub')
    parser.add_argument('--boundary', type=int, default=None,
                        help='Frontera bit 0/1 en µs (default: auto)')
    args = parser.parse_args()

    print(f"\n{'═'*52}")
    print(f"  Flipper Audit Toolkit — Comparador Sub-GHz")
    print(f"{'═'*52}")

    name1 = os.path.basename(args.file1).replace('.sub', '')
    name2 = os.path.basename(args.file2).replace('.sub', '')

    print(f"\n  Archivo 1 : {name1}")
    code1, b1 = get_clean_code(args.file1, args.boundary)
    if not code1:
        print("  ❌ No se pudo decodificar archivo 1")
        sys.exit(1)
    print(f"  Código    : {code1} ({len(code1)} bits)")

    print(f"\n  Archivo 2 : {name2}")
    code2, b2 = get_clean_code(args.file2, args.boundary)
    if not code2:
        print("  ❌ No se pudo decodificar archivo 2")
        sys.exit(1)
    print(f"  Código    : {code2} ({len(code2)} bits)")

    diffs = compare_bits(code1, code2)
    minlen = min(len(code1), len(code2))
    similitud = 100 * (1 - len(diffs) / minlen)

    print(f"\n{'─'*52}")
    print(f"  Similitud      : {similitud:.1f}%")
    print(f"  Bits diferentes: {len(diffs)} de {minlen}")

    if similitud == 100:
        print(f"\n  ✓ Los dos archivos tienen el mismo código.")
        print(f"    Probablemente es el mismo botón grabado dos veces.")
    elif similitud > 80:
        print(f"\n  ⚡ Código muy similar — probable mismo ID, diferente comando.")
        print(f"    Los bits que cambian son el COMANDO.")
    elif similitud > 50:
        print(f"\n  ⚠ Diferencias moderadas — pueden ser botones distintos")
        print(f"    o controles diferentes.")
    else:
        print(f"\n  ✗ Señales muy diferentes — probablemente dispositivos distintos.")

    print(f"\n{'─'*52}")
    print(f"  Comparación byte a byte:")
    print_comparison(code1, code2, name1[:12], name2[:12])

    print(f"\n{'─'*52}")
    print(f"  Posiciones exactas con diferencia:")
    if diffs:
        for d in diffs:
            print(f"    Bit {d+1:<4} → {name1}: {code1[d]}  {name2}: {code2[d]}")
    else:
        print(f"    Ninguna — son idénticos")

    print(f"\n{'═'*52}\n")


if __name__ == '__main__':
    main()
