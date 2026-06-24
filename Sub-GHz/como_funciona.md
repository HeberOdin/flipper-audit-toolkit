# Cómo funciona — Notas de aprendizaje

## Sub-GHz y OOK

### ¿Qué es OOK?
OOK (On-Off Keying) es la modulación más simple de radio:
- Radio **encendida** durante X microsegundos = pulso
- Radio **apagada** durante X microsegundos = silencio
- Alternando pulsos y silencios se transmiten bits

### Estructura de una señal típica
```
[RUIDO] → [SYNC] → [DATOS] → [GAP] → [SYNC] → [DATOS] → [GAP] → ...
```

- **Ruido**: lo que el Flipper captura antes de que empieces a presionar el botón
- **SYNC**: pulso muy largo (~70,000µs) que avisa al receptor "viene un comando"
- **DATOS**: pulsos cortos (~260µs = bit 0) y largos (~580µs = bit 1)
- **GAP**: silencio largo (~5,000µs) que separa repeticiones del mismo comando

### Frontera de decisión
Los pulsos no son exactamente iguales — varían por temperatura, batería, interferencias.
Por eso se usa una **frontera** (punto medio entre los dos valores):

```
< 420µs → bit 0
≥ 420µs → bit 1
```

### Código fijo vs Rolling Code
- **Código fijo**: el mismo comando siempre manda los mismos bits (persianas, timbres)
- **Rolling Code**: cada pulsación manda un código diferente (llaves de autos modernos)

Para detectarlo: graba el mismo botón 3 veces y compara. Si son iguales = código fijo.

---

## Caso real — Persiana 433.92 MHz

**Frecuencia**: 433.920 MHz  
**Modulación**: OOK (FuriHalSubGhzPresetOok650Async)  
**Tipo**: Código fijo  
**Bits**: 65  

**Código decodificado (botón abrir)**:
```
10100011 11000110 11010111 01001100 00000001 00000000 00001011 11110101 1
```

**En hex**:
```
0xa3 0xc6 0xd7 0x4c 0x01 0x00 0x0b 0xf5
```

**Hipótesis de estructura**:
- Bytes 1-4 (`0xa3 0xc6 0xd7 0x4c`): ID del control (número de serie único)
- Bytes 5-8 (`0x01 0x00 0x0b 0xf5`): Comando (abrir)

Para confirmar: decodificar el botón "bajar" y verificar que bytes 1-4 sean iguales.

---

## Herramientas usadas

- **Flipper Zero** — captura de señal con Sub-GHz Read RAW
- **Flipper Lab Pulse Plotter** — visualización de pulsos
- **Universal Radio Hacker** — análisis de señal
- **clean_sub.py** — generación de archivo limpio

---

*Estas notas documentan aprendizaje en dispositivos propios.*
