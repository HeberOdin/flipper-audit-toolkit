"""
subghz/clean_sub.py
Limpia un archivo .sub RAW del Flipper Zero y genera una versión
con el código puro — sin ruido, sin pulsos irregulares al inicio.

Uso:
    python subghz/clean_sub.py archivo.sub
    python subghz/clean_sub.py archivo.sub --repetitions 5
    python subghz/clean_sub.py archivo.sub --boundary 420 --output limpio.sub
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.signal import (
    parse_sub_file, extract_clean_blocks, decode_bits,
    find_boundary, bits_to_hex
)


def build_clean_sub(bits, meta, short=260, long=580, silence=620,
                     sync=70471, sync_silence=626, gap=5000, repetitions=5):
    """Construye el contenido de un archivo .sub limpio."""

    def build_rep(bits):
        pulses = [sync, -sync_silence]
        for bit in bits:
            pulses.append(long if bit == '1' else short)
            pulses.append(-silence)
        return pulses

    all_pulses = []
    for i in range(repetitions):
        all_pulses.extend(build_rep(bits))
        if i < repetitions - 1:
            all_pulses.append(-gap)

    raw_str = ' '.join(str(p) for p in all_pulses)
    freq = meta.get('Frequency', '433920000')
    preset = meta.get('Preset', 'FuriHalSubGhzPresetOok650Async')

    return (
        f"Filetype: Flipper SubGhz RAW File\n"
        f"Version: 1\n"
        f"Frequency: {freq}\n"
        f"Preset: {preset}\n"
        f"Protocol: RAW\n"
        f"RAW_Data: {raw_str}\n"
    )


def main():
    parser = argparse.ArgumentParser(
        description='Limpia un archivo .sub RAW del Flipper Zero'
    )
    parser.add_argument('input', help='Archivo .sub de entrada')
    parser.add_argument('--boundary', type=int, default=None,
                        help='Frontera entre bit 0 y bit 1 en µs (default: auto)')
    parser.add_argument('--repetitions', type=int, default=5,
                        help='Número de repeticiones del código (default: 5)')
    parser.add_argument('--output', type=str, default=None,
                        help='Nombre del archivo de salida (default: input_limpio.sub)')
    parser.add_argument('--short', type=int, default=260, help='Duración bit 0 en µs')
    parser.add_argument('--long', type=int, default=580, help='Duración bit 1 en µs')
    parser.add_argument('--sync', type=int, default=70471, help='Duración SYNC en µs')
    args = parser.parse_args()

    # Leer archivo
    print(f"\n📂 Leyendo: {args.input}")
    meta, pulses = parse_sub_file(args.input)
    print(f"   Frecuencia : {meta.get('Frequency', '?')} Hz")
    print(f"   Preset     : {meta.get('Preset', '?')}")
    print(f"   Pulsos raw : {len(pulses)}")

    # Extraer bloques limpios
    blocks = extract_clean_blocks(pulses)
    print(f"\n🔍 Bloques de datos encontrados: {len(blocks)}")

    if not blocks:
        print("❌ No se encontraron bloques de datos. Revisa el archivo.")
        sys.exit(1)

    # Calcular frontera
    all_data = [p for b in blocks for p in b]
    boundary = args.boundary or find_boundary(all_data)
    print(f"   Frontera   : {boundary} µs")

    # Decodificar cada bloque
    decoded = [decode_bits(b, boundary) for b in blocks]
    lengths = [len(d) for d in decoded]

    print(f"\n📊 Bits por bloque: {lengths}")

    # Verificar similitud entre repeticiones
    ref = max(decoded, key=len)
    matches = sum(1 for d in decoded if d == ref)
    print(f"   Bloques idénticos al de referencia: {matches}/{len(decoded)}")

    # Tomar el código más frecuente
    from collections import Counter
    code = Counter(decoded).most_common(1)[0][0]
    hex_bytes = bits_to_hex(code)

    print(f"\n✅ Código limpio ({len(code)} bits):")
    print(f"   Binario : {code}")
    print(f"   Hex     : {' '.join(hex_bytes)}")

    # Generar archivo limpio
    content = build_clean_sub(
        code, meta,
        short=args.short,
        long=args.long,
        sync=args.sync,
        repetitions=args.repetitions
    )

    # Nombre de salida
    if args.output:
        out_path = args.output
    else:
        base = os.path.splitext(args.input)[0]
        out_path = f"{base}_limpio.sub"

    with open(out_path, 'w') as f:
        f.write(content)

    print(f"\n💾 Archivo limpio guardado: {out_path}")
    print(f"   Repeticiones : {args.repetitions}")
    print(f"   Listo para cargar al Flipper via qFlipper\n")


if __name__ == '__main__':
    main()
