# Generador de Códigos QR

Herramienta para generar códigos QR con números de teléfono de sucursales y combinarlos en un PDF.

## Instrucciones de uso

### 1. Configurar teléfonos de sucursales

Edita el archivo `phones.json` e ingresa los números de teléfono de cada sucursal:

```json
{
  "sucursal_1": "+54911234567",
  "sucursal_2": "+54912345678",
  ...
}
```

### 2. Generar códigos QR

Ejecuta el siguiente comando para generar los códigos QR:

```bash
python batch.py --text "Hola, quisiera pedir un costillar." --outdir qrs
```

Esto creará códigos QR con el texto especificado en la carpeta `qrs/`.

### 3. Componer PDF

Finalmente, ejecuta este comando para combinar todos los códigos QR en un PDF:

```bash
python compose_qr_pdf.py
```

El archivo PDF generado estará disponible en la carpeta `salida/`.

## Miniweb

La carpeta `web/` contiene una versión web para generar un afiche individual desde un teléfono argentino. La miniweb compone el QR sobre `plantilla.png` en el navegador y permite descargar la imagen PNG.

Para probarla localmente, desde la raíz del proyecto ejecuta:

```bash
python -m http.server 8000
```

Luego abre `http://localhost:8000/web/`. Se requiere conexión a internet para cargar la librería de generación de QR.
