"""
utils/signal.py
Funciones compartidas para análisis de señales del Flipper Zero.
"""

import re


def parse_sub_file(filepath):
    """Lee un archivo .sub y devuelve metadata + lista de pulsos."""
    meta = {}
    pulses = []

    with open(filepath, 'r') as f:
        for line in f:
            line = line.strip()
            if line.startswith('RAW_Data:'):
                nums = re.findall(r'-?\d+', line.replace('RAW_Data:', ''))
                pulses.extend([int(n) for n in nums if abs(int(n)) > 10])
            elif ':' in line:
                key, _, val = line.partition(':')
                meta[key.strip()] = val.strip()

    return meta, pulses


def find_gaps(pulses, threshold=4000):
    """Devuelve índices de los silencios grandes (separadores entre repeticiones)."""
    return [i for i, p in enumerate(pulses) if p < -threshold]


def find_syncs(pulses, threshold=4000):
    """Devuelve índices de los pulsos grandes (SYNC)."""
    return [i for i, p in enumerate(pulses) if p > threshold]


def extract_data_pulses(block, min_val=150, max_val=700):
    """Filtra un bloque dejando solo pulsos de datos (sin SYNC ni ruido)."""
    return [p for p in block if min_val < p < max_val]


def decode_bits(pulses, boundary=420):
    """
    Convierte lista de pulsos positivos a string de bits.
    Pulso < boundary → '0', pulso >= boundary → '1'
    """
    return ''.join('1' if p >= boundary else '0' for p in pulses)


def bits_to_hex(bitstr):
    """Convierte string de bits a lista de valores hex por byte."""
    result = []
    for i in range(0, len(bitstr) - 7, 8):
        byte = bitstr[i:i+8]
        result.append(hex(int(byte, 2)))
    return result


def extract_clean_blocks(pulses, gap_threshold=4000, sync_threshold=4000,
                          data_min=150, data_max=700):
    """
    Extrae bloques de datos limpios entre GAPs.
    Devuelve lista de listas de pulsos de datos.
    """
    gap_indices = find_gaps(pulses, gap_threshold)
    blocks = []
    prev = 0

    for gap_i in gap_indices:
        raw = pulses[prev:gap_i]
        data = extract_data_pulses(raw, data_min, data_max)
        if len(data) > 20:
            blocks.append(data)
        prev = gap_i + 1

    # Último bloque después del último GAP
    raw = pulses[prev:]
    data = extract_data_pulses(raw, data_min, data_max)
    if len(data) > 20:
        blocks.append(data)

    return blocks


def find_boundary(pulses):
    """
    Calcula automáticamente la frontera óptima entre bit 0 y bit 1
    buscando el valle entre los dos grupos de pulsos.
    """
    data = [p for p in pulses if 150 < p < 700]
    if not data:
        return 420  # default

    # Histograma simple
    bins = {}
    for p in data:
        b = (p // 50) * 50
        bins[b] = bins.get(b, 0) + 1

    sorted_bins = sorted(bins.keys())
    if len(sorted_bins) < 2:
        return 420

    # Encontrar el valle entre los dos picos
    max1 = max(sorted_bins[:len(sorted_bins)//2], key=lambda x: bins.get(x, 0))
    max2 = max(sorted_bins[len(sorted_bins)//2:], key=lambda x: bins.get(x, 0))

    return (max1 + max2) // 2
