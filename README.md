# Generador de códigos QR para WhatsApp

Este proyecto genera códigos QR que abren una conversación de WhatsApp con el mensaje **“Hola, quisiera pedir un costillar.”**. Incluye una miniweb para generar y descargar un afiche individual y herramientas Python para generar QRs de varias sucursales y reunirlos en un PDF.

## Miniweb

La miniweb es un sitio estático en la raíz del repositorio:

- `index.html`: formulario y resultado/descarga.
- `styles.css`: estilos adaptables a dispositivos móviles y escritorio.
- `app.js`: valida y normaliza el teléfono, genera el enlace de WhatsApp y compone la imagen.
- `plantilla.png`: afiche base donde se inserta el QR.

### Uso

1. Abrí el sitio publicado en GitHub Pages o, para probarlo localmente, ejecutá desde la raíz del repositorio:

   ```bash
   python -m http.server 8000
   ```

2. Visitá `http://localhost:8000/`.
3. Ingresá el teléfono de WhatsApp y elegí **Generar imagen**.
4. Descargá el PNG del afiche.

Se aceptan formatos nacionales e internacionales; por ejemplo, `AAA XXX‑XXXX` (formato ilustrativo). La web quita separadores y prefijos nacionales/internacionales, admite el `15` doméstico y genera el destino móvil argentino `549...`. El QR se coloca sobre la plantilla original de 3508 × 4961 píxeles, en la posición definida por `QR_BOX` en `app.js` (x: 2225, y: 4457, tamaño: 450 × 450). El mensaje prellenado se define en la constante `MESSAGE` de ese archivo.

La generación y composición ocurren en el navegador: el sitio no guarda ni envía el número a un backend. El número queda codificado en el QR para que WhatsApp sepa a qué teléfono escribir. La miniweb carga la librería QRCode.js 1.0.0 desde cdnjs, por lo que necesita conexión a internet para generar el código.

### Publicar con GitHub Pages

1. Confirmá que `index.html`, `styles.css`, `app.js` y `plantilla.png` estén en la raíz del repositorio.
2. En GitHub, abrí **Settings → Pages**.
3. En **Build and deployment**, seleccioná **Deploy from a branch**, elegí la rama publicada y la carpeta **/(root)**.
4. Guardá los cambios y esperá a que termine el despliegue. GitHub mostrará la URL del sitio en esa misma sección.

## Generadores Python

### Preparar teléfonos

Creá `phones.json` solo en tu equipo. Git lo ignora: no lo subas al repositorio. Usá el código de sucursal como clave y el teléfono autorizado como valor. El siguiente contenido es solo un ejemplo de estructura:

```json
{
  "375": "REEMPLAZAR_POR_TELEFONO_AUTORIZADO",
  "376": "REEMPLAZAR_POR_TELEFONO_AUTORIZADO"
}
```

Los teléfonos para `batch.py --ar-mobile` pueden incluir separadores y prefijos nacionales `0`/`15`; no incluyas el código de país `54` en esos valores.

### Instalar dependencias

Desde la raíz del repositorio:

```bash
python -m pip install --upgrade pillow "qrcode[pil]"
```

### Generar QRs

`batch.py` crea un QR por sucursal en `qrs/`. Para normalizar números móviles argentinos:

```bash
python batch.py --text "Hola, quisiera pedir un costillar." --outdir qrs --ar-mobile
```

Opciones útiles:

- `--json`: archivo de teléfonos (por defecto `phones.json`).
- `--outdir`: carpeta de QRs generados (por defecto `qrs`).
- `--suc`: genera únicamente la sucursal indicada, por ejemplo `--suc 375`.
- `--country`: código de país sin `+` (por defecto `54`).
- `--ar-mobile`: convierte el número argentino al formato móvil de WhatsApp `549...`, quitando `0` y `15` cuando corresponda.

`index.py` es el generador individual anterior: recibe una sucursal existente en `phones.json` y escribe un QR PNG. Anteponé `--country` (por defecto `54`) al teléfono configurado:

```bash
python index.py --suc 375 --text "Hola, quisiera pedir un costillar." --out whatsapp_qr.png
```

### Componer afiches y PDF

Después de generar los QRs con `batch.py`, ejecutá:

```bash
python compose_qr_pdf.py
```

El script usa `plantilla.png`, coloca cada QR en la posición configurada en `compose_qr_pdf.py` y rotula la sucursal. Guarda un PNG por sucursal y el PDF multipágina en `salida/` (por ejemplo, `salida/final_qr_375.png` y `salida/fichas_qr.pdf`). Los QRs de entrada deben estar en `qrs/` y nombrarse como `qr_375.png`.
