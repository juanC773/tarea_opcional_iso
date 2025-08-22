# Verificador de Hash Ubuntu

Verifica la integridad de archivos ISO de Ubuntu comparando hashes.

## Uso

**Interfaz gráfica:**
```bash
python verificador_gui.py
```



## Requisitos

- Python 3.6+
- Archivos: ISO de Ubuntu + SHA256SUMS.txt

## Descarga los archivos

1. Descarga ISO desde ubuntu.com
2. Descarga SHA256SUMS de la misma página
3. Ejecuta el verificador

## Resultado

- Hash coincide = Archivo válido
- Hash diferente = Archivo corrupto

Tiempo estimado: 3-10 minutos para ISOs de 3-4GB.