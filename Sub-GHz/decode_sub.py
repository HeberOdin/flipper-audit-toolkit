"""
subghz/decode_sub.py
Decodifica un archivo .sub RAW del Flipper Zero a binario y hex.
Muestra la estructura completa: SYNC, datos, GAPs y repeticiones.

Uso:
    python subghz/decode_sub.py archivo.sub
    python subghz/decode_sub.py archivo.sub --boundary 420
    python subghz/decode_sub.py archivo.sub --verbose
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.signal import (
    parse_sub_file, extract_clean_blocks, decode_bits,
    find_boundary, bits_to_hex
)


def print_bits_grouped(bitstr, group=8):
    """Imprime bits agrupados en bytes con su valor hex."""
    print(f"\n   {'Byte':<6} {'Binario':<12} {'Hex':<8} {'Decimal':<8} {'Tipo'}")
    print(f"   {'─'*46}")
    for i in range(0, len(bitstr), group):
        byte = bitstr[i:i+group]
        num = i // group + 1
        if len(byte) == group:
            hexval = hex(int(byte, 2))
            decval = int(byte, 2)
            tipo = 'ID' if num <= 4 else 'CMD'
            print(f"   {num:<6} {byte:<12} {hexval:<8} {decval:<8} {tipo}")
        else:
            print(f"   {'?':<6} {byte:<12} {'incompleto':<8}")


def main():
    parser = argparse.ArgumentParser(
        description='Decodifica un archivo .sub del Flipper Zero'
    )
    parser.add_argument('input', help='Archivo .sub de entrada')
    parser.add_argument('--boundary', type=int, default=None,
                        help='Frontera bit 0/1 en µs (default: auto)')
    parser.add_argument('--verbose', action='store_true',
                        help='Mostrar todos los bloques encontrados')
    args = parser.parse_args()

    print(f"\n{'═'*50}")
    print(f"  Flipper Audit Toolkit — Decodificador Sub-GHz")
    print(f"{'═'*50}")

    meta, pulses = parse_sub_file(args.input)
    freq_mhz = int(meta.get('Frequency', 433920000)) / 1_000_000
    print(f"\n  Archivo   : {os.path.basename(args.input)}")
    print(f"  Frecuencia: {freq_mhz:.3f} MHz")
    print(f"  Preset    : {meta.get('Preset', '?')}")
    print(f"  Protocolo : {meta.get('Protocol', '?')}")

    blocks = extract_clean_blocks(pulses)

    if not blocks:
        print("\n❌ No se encontraron bloques de datos.")
        sys.exit(1)

    all_data = [p for b in blocks for p in b]
    boundary = args.boundary or find_boundary(all_data)

    print(f"\n  Frontera automática : {boundary} µs")
    print(f"  Bloques encontrados : {len(blocks)}")

    decoded = [decode_bits(b, boundary) for b in blocks]

    if args.verbose:
        print(f"\n{'─'*50}")
        print("  Todos los bloques:")
        for i, (bits, block) in enumerate(zip(decoded, blocks)):
            print(f"\n  Bloque {i+1} ({len(bits)} bits): {bits}")

    # Código más frecuente
    from collections import Counter
    code, count = Counter(decoded).most_common(1)[0]

    print(f"\n{'─'*50}")
    print(f"  Código más repetido ({count}/{len(decoded)} veces)")
    print(f"  Tipo de código: {'FIJO ✓' if count > 1 else 'VERIFICAR — solo 1 muestra'}")
    print(f"\n  Binario ({len(code)} bits):")
    print(f"  {code}")

    print_bits_grouped(code)

    hex_bytes = bits_to_hex(code)
    print(f"\n  Hex completo: {' '.join(hex_bytes)}")
    print(f"\n{'═'*50}\n")


if __name__ == '__main__':
    main()
