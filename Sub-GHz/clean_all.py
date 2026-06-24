"""
subghz/clean_all.py
Procesa todos los archivos .sub de la carpeta Raw/ y guarda las versiones
limpias en la carpeta Clean/.

Uso:
    python clean_all.py
    python clean_all.py --repetitions 5
"""

import argparse
import os
import sys
from pathlib import Path
from collections import Counter

from signal import (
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


def clean_file(input_path, output_path, boundary=None, repetitions=5,
               short=260, long=580, sync=70471):
    """Procesa un archivo .sub y lo guarda limpio."""
    try:
        # Leer archivo
        meta, pulses = parse_sub_file(input_path)

        # Extraer bloques limpios
        blocks = extract_clean_blocks(pulses)
        if not blocks:
            print(f"   ⚠️  No se encontraron bloques de datos")
            return False

        # Calcular frontera
        all_data = [p for b in blocks for p in b]
        b = boundary or find_boundary(all_data)

        # Decodificar
        decoded = [decode_bits(block, b) for block in blocks]

        # Tomar el código más frecuente
        code = Counter(decoded).most_common(1)[0][0]

        # Generar archivo limpio
        content = build_clean_sub(
            code, meta,
            short=short,
            long=long,
            sync=sync,
            repetitions=repetitions
        )

        # Guardar
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w') as f:
            f.write(content)

        hex_bytes = bits_to_hex(code)
        print(f"   ✅ {len(code)} bits → {' '.join(hex_bytes)}")
        return True

    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Limpia todos los archivos .sub de Raw/ a Clean/'
    )
    parser.add_argument('--repetitions', type=int, default=5,
                        help='Número de repeticiones del código (default: 5)')
    parser.add_argument('--short', type=int, default=260, help='Duración bit 0 en µs')
    parser.add_argument('--long', type=int, default=580, help='Duración bit 1 en µs')
    parser.add_argument('--sync', type=int, default=70471, help='Duración SYNC en µs')
    args = parser.parse_args()

    # Obtener ruta del script y crear rutas a Raw/ y Clean/
    script_dir = os.path.dirname(os.path.abspath(__file__))
    raw_dir = os.path.join(script_dir, 'Raw')
    clean_dir = os.path.join(script_dir, 'Clean')

    # Verificar que Raw existe
    if not os.path.isdir(raw_dir):
        print(f"❌ Carpeta Raw no encontrada: {raw_dir}")
        sys.exit(1)

    # Listar archivos .sub
    sub_files = sorted(Path(raw_dir).glob('*.sub'))
    if not sub_files:
        print(f"❌ No hay archivos .sub en {raw_dir}")
        sys.exit(1)

    print(f"\n🔄 Procesando {len(sub_files)} archivo(s)...\n")

    success_count = 0
    for sub_file in sub_files:
        input_path = str(sub_file)
        # Nombre de salida: reemplazar Raw por Clean, mantener nombre original
        filename = sub_file.name.replace('.sub', '_limpio.sub')
        output_path = os.path.join(clean_dir, filename)

        print(f"📄 {sub_file.name}")
        if clean_file(input_path, output_path, repetitions=args.repetitions,
                     short=args.short, long=args.long, sync=args.sync):
            success_count += 1

    print(f"\n✨ Completado: {success_count}/{len(sub_files)} archivos procesados")
    print(f"   Resultados guardados en: {clean_dir}\n")


if __name__ == '__main__':
    main()
