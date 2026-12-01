# Cuadra: generador de códigos QR

Convierte enlaces, números de WhatsApp, redes WiFi y texto en códigos QR. Todo en el navegador, sin librerías ni servidor.

**En vivo:** https://pepewowpython.github.io/qr/

## Funciones

- Cuatro tipos de contenido: enlace (añade `https://` si falta), WhatsApp con mensaje inicial, WiFi (WPA, WEP o abierta, red oculta) y texto
- Formas: cuadrados, redondeados o puntos
- Colores, logo en el centro y texto debajo del código
- Aviso si el contraste es bajo o si el código está invertido
- Descarga en PNG (512, 1024 o 2048 px) o SVG, o copia la imagen al portapapeles
- Enlace directo con el contenido ya escrito: `?url=https://…`

## Estructura

```
qr/
├── index.html              Generador
├── privacidad.html         Privacidad y condiciones de uso
├── whatsapp/, wifi/, menu-restaurante/, instagram/, ubicacion/, resenas-google/
│                           Páginas por caso de uso (generadas)
├── scripts/generar-paginas.py  Genera las páginas de casos de uso desde index.html
├── assets/
│   ├── css/styles.css      Estilos
│   ├── js/qr.js            Codificador QR propio (ISO/IEC 18004, modo byte, versiones 1-40)
│   ├── js/app.js           Interfaz, dibujo en SVG y canvas, descargas
│   └── img/                Favicon e imagen para redes
└── LICENSE
```

## Cómo funciona el codificador

`assets/js/qr.js` convierte el texto a UTF-8 y lo codifica en modo byte. Elige la versión (tamaño) más pequeña donde cabe el contenido para el nivel de corrección elegido. Calcula la corrección de errores Reed-Solomon en GF(256), intercala los bloques y coloca los patrones de posición, alineación, tiempo, formato y versión. Después prueba las 8 máscaras y se queda con la de menor penalización. Con logo se fuerza el nivel de corrección máximo (H) y el logo tapa como mucho ~4 % del código.

Se validó decodificando con OpenCV códigos de las versiones 1 a 40, en los cuatro niveles de corrección, y los PNG exportados en todas las combinaciones de forma, logo y texto.

## Páginas de casos de uso

Cada carpeta (`whatsapp/`, `wifi/`, …) es una página para una búsqueda concreta, con la pestaña, el ejemplo y el texto del código ya puestos. Se generan con `python3 scripts/generar-paginas.py`. Para añadir una, agrega una entrada a `PAGINAS` con textos propios y vuelve a ejecutarlo. **Si cambias `index.html`, ejecuta el script otra vez** para que las páginas hereden el cambio. Las URL nuevas también deben añadirse al sitemap del repo raíz (`OTRAS_APPS` en `scripts/generar-conversiones.py` de PepewowPython.github.io).

## Desarrollo local

```bash
python3 -m http.server 8000
# abre http://localhost:8000
```

## Anuncios

Usa la misma cuenta de AdSense que [Muda](https://github.com/PepewowPython/PepewowPython.github.io) (`ca-pub-4156180543748406`). El `ads.txt` vive en la raíz del dominio, en el repo de Muda. Cuando AdSense apruebe el sitio, descomenta el bloque `<ins class="adsbygoogle">` de `index.html` y pon el ID del bloque de anuncios.

## Licencia

[MIT](LICENSE)
