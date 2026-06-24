# Flipper Audit Toolkit 🐬

Colección de herramientas para análisis y aprendizaje de señales de radio, NFC e infrarrojo usando el Flipper Zero.

> **Propósito educativo** — todas las herramientas están diseñadas para usarse en dispositivos propios o con permiso explícito.

## Herramientas disponibles

### Sub-GHz
| Script | Descripción |
|---|---|
| `subghz/clean_sub.py` | Limpia archivos `.sub` RAW y genera una versión con código puro |
| `subghz/decode_sub.py` | Decodifica bits de un archivo `.sub` usando frontera ajustable |
| `subghz/compare_sub.py` | Compara dos archivos `.sub` para detectar diferencias en el código |

### NFC (próximamente)
| Script | Descripción |
|---|---|
| `nfc/parse_nfc.py` | Parsea archivos `.nfc` del Flipper y muestra la estructura |

### IR (próximamente)
| Script | Descripción |
|---|---|
| `ir/parse_ir.py` | Analiza archivos `.ir` del Flipper |

## Instalación

```bash
git clone https://github.com/TU_USUARIO/flipper-audit-toolkit.git
cd flipper-audit-toolkit
pip install -r requirements.txt
```

## Uso rápido

```bash
# Limpiar un archivo .sub
python subghz/clean_sub.py mi_señal.sub

# Decodificar a binario
python subghz/decode_sub.py mi_señal.sub

# Comparar dos archivos
python subghz/compare_sub.py abrir.sub cerrar.sub
```

## Estructura del proyecto

```
flipper-audit-toolkit/
├── subghz/
│   ├── clean_sub.py       # Limpiador de archivos RAW
│   ├── decode_sub.py      # Decodificador a binario/hex
│   └── compare_sub.py     # Comparador de señales
├── nfc/
│   └── parse_nfc.py       # Parser de archivos NFC
├── ir/
│   └── parse_ir.py        # Parser de archivos IR
├── utils/
│   └── signal.py          # Funciones compartidas
├── docs/
│   └── como_funciona.md   # Notas de aprendizaje
├── requirements.txt
└── README.md
```

## Aprendizaje

Este toolkit nació del análisis real de una persiana con Flipper Zero.
Ver `docs/como_funciona.md` para notas sobre OOK, SYNC, GAP y frontera de decisión.

## Contribuir

Si encuentras un protocolo nuevo o mejoras alguna herramienta, abre un PR.

---
Construido con fines educativos y de hacking ético.
