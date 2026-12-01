#!/usr/bin/env python3
"""Genera las páginas de casos de uso de Cuadra (<slug>/index.html) a partir de index.html.

Cada página reutiliza el generador con la pestaña, el ejemplo y el texto del código ya puestos
(<body data-kind data-placeholder data-caption>), y tiene título, textos y preguntas propios.
También actualiza el bloque "Códigos QR para..." de index.html.

Uso, desde la raíz del repo:  python3 scripts/generar-paginas.py
Después, añade las URL nuevas a OTRAS_APPS en el sitemap del repo raíz (PepewowPython.github.io).
"""
import html
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASE = "https://pepewowpython.github.io/qr/"

PAGINAS = [
    dict(slug="whatsapp", kind="wa", nombre="WhatsApp", caption="Escríbenos",
         titulo="Código QR para WhatsApp gratis, con mensaje incluido",
         desc="Crea un código QR que abre un chat de WhatsApp con tu número y un mensaje ya escrito. Gratis, sin registro y sin caducidad.",
         h1="Crea un código QR para tu WhatsApp.",
         lede="Quien lo escanea abre un chat contigo con el mensaje ya escrito, sin guardar tu número.",
         guia=["El código lleva un enlace de WhatsApp (wa.me) con tu número y, si quieres, un mensaje inicial. Funciona con WhatsApp y WhatsApp Business, en Android y iPhone.",
               "Escribe el número con el indicativo del país y sin el signo +, espacios ni ceros iniciales: para Colombia, 57 seguido de los 10 dígitos del celular."],
         pasos=[("Escribe tu número", "Con el indicativo del país, por ejemplo 57 300 123 4567."),
                ("Añade un mensaje", "Por ejemplo «Hola, quiero hacer un pedido». Es opcional."),
                ("Descarga e imprime", "Ponlo en tu vitrina, empaques, tarjetas o publicaciones.")],
         faq=[("¿Funciona con WhatsApp Business?", "Sí. El enlace abre un chat con el número, sea una cuenta personal o de empresa."),
              ("¿La otra persona necesita guardar mi número?", "No. El chat se abre directamente al escanear."),
              ("¿Se ve mi número?", "Sí. Al abrir el chat, la persona ve tu número, como en cualquier conversación de WhatsApp.")]),
    dict(slug="wifi", kind="wifi", nombre="WiFi", caption="WiFi gratis",
         titulo="Código QR para compartir tu WiFi sin dictar la contraseña",
         desc="Crea un código QR para que tus invitados o clientes se conecten a tu WiFi escaneándolo con la cámara. Gratis y sin enviar tu contraseña a ningún servidor.",
         h1="Comparte tu WiFi con un código QR.",
         lede="Tus invitados apuntan la cámara y se conectan, sin escribir contraseñas largas.",
         guia=["El código guarda el nombre de la red, el tipo de seguridad y la contraseña en el formato que leen las cámaras de la mayoría de teléfonos actuales, en iPhone y Android.",
               "La contraseña nunca sale de tu navegador: el código se genera en tu equipo. Pero cualquiera que vea el código impreso podrá conectarse, así que para negocios conviene una red de invitados."],
         pasos=[("Escribe el nombre de la red", "Exactamente como aparece en el teléfono, con mayúsculas y símbolos."),
                ("Añade la contraseña", "Y elige el tipo de seguridad; casi siempre es WPA/WPA2/WPA3."),
                ("Imprime y pega", "En la recepción, la mesa o la nevera. Pruébalo antes con tu teléfono.")],
         faq=[("¿Qué pasa si cambio la contraseña?", "El código deja de funcionar. Crea uno nuevo con la contraseña actual."),
              ("¿Funciona en iPhone y Android?", "Sí, en la mayoría de teléfonos actuales basta con la cámara. En algunos Android antiguos hace falta una app lectora de QR."),
              ("¿Es seguro?", "El código no se sube a ningún lado, pero quien lo vea puede conectarse. Usa una red de invitados si lo vas a mostrar al público.")]),
    dict(slug="menu-restaurante", kind="link", nombre="menú de restaurante", caption="Ver menú",
         placeholder="https://drive.google.com/file/d/…/view",
         titulo="Código QR para el menú de tu restaurante, gratis y sin caducidad",
         desc="Crea un código QR para tu carta o menú digital. Enlaza tu PDF o página, personaliza colores y logo, y descárgalo listo para imprimir.",
         h1="Pon tu menú en un código QR.",
         lede="Tus clientes escanean desde la mesa y ven la carta en su teléfono.",
         guia=["Primero publica tu menú en internet: un PDF en Google Drive compartido como «Cualquier persona con el enlace», una página de tu sitio o tu perfil de Google. Luego pega ese enlace aquí.",
               "Para cambiar precios sin reimprimir, apunta el código a un enlace que puedas actualizar. En Google Drive, «Administrar versiones» reemplaza el PDF y conserva el mismo enlace."],
         pasos=[("Publica tu menú", "En Google Drive, tu sitio web o tu perfil de negocio."),
                ("Pega el enlace", "Añade tu logo y el texto «Ver menú» para que se entienda qué es."),
                ("Imprime para cada mesa", "En PNG grande o SVG para la imprenta, de al menos 3 × 3 cm.")],
         faq=[("¿Tengo que pagar para que no caduque?", "No. El código guarda el enlace directamente y funciona mientras exista el menú al que apunta."),
              ("¿Cómo actualizo el menú sin reimprimir?", "Mantén el mismo enlace y cambia el contenido. En Drive usa «Administrar versiones» para subir el PDF nuevo."),
              ("¿De qué tamaño lo imprimo?", "Al menos 3 × 3 cm para leerlo desde la mesa. Prueba con dos teléfonos antes de imprimir todos.")]),
    dict(slug="instagram", kind="link", nombre="Instagram", caption="Síguenos",
         placeholder="https://instagram.com/tu_usuario",
         titulo="Código QR para Instagram: lleva a tu perfil con un escaneo",
         desc="Crea un código QR que abre tu perfil de Instagram. Personaliza colores y logo, y descárgalo para tarjetas, empaques o tu local.",
         h1="Lleva gente a tu Instagram con un código QR.",
         lede="Pega el enlace de tu perfil y descarga un código listo para tarjetas, empaques y vitrinas.",
         guia=["Usa el enlace de tu perfil: instagram.com/ seguido de tu nombre de usuario. Si la persona tiene la app instalada, el teléfono la abre directamente en tu perfil.",
               "Sirve igual para TikTok, Facebook, YouTube o cualquier red: pega el enlace de tu perfil o de una publicación concreta."],
         pasos=[("Copia tu enlace", "Por ejemplo https://instagram.com/tu_usuario."),
                ("Dale tu estilo", "Elige colores de tu marca, añade tu logo y el texto «Síguenos»."),
                ("Úsalo donde te vean", "Tarjetas, empaques, stickers, mostrador o historias.")],
         faq=[("¿Abre la app de Instagram?", "Sí, si está instalada. Si no, abre el perfil en el navegador."),
              ("¿Puedo enlazar a una publicación concreta?", "Sí. Copia el enlace de la publicación y pégalo en lugar del perfil."),
              ("¿Sirve para TikTok o Facebook?", "Sí. Funciona con el enlace de cualquier perfil o publicación.")]),
    dict(slug="ubicacion", kind="link", nombre="ubicación en Google Maps", caption="Cómo llegar",
         placeholder="https://maps.app.goo.gl/…",
         titulo="Código QR de ubicación para Google Maps",
         desc="Crea un código QR que abre tu dirección en Google Maps. Ideal para invitaciones, eventos, tarjetas y locales. Gratis y sin caducidad.",
         h1="Comparte tu ubicación con un código QR.",
         lede="Quien lo escanea abre Google Maps con tu dirección y puede pedir indicaciones al instante.",
         guia=["En Google Maps busca tu dirección o negocio, toca «Compartir» y copia el enlace (empieza por maps.app.goo.gl). Pégalo aquí.",
               "Es útil en invitaciones de bodas y eventos, en tarjetas de presentación y en la puerta de locales difíciles de encontrar."],
         pasos=[("Busca el lugar en Google Maps", "Tu negocio, el salón del evento o tu casa."),
                ("Copia el enlace de «Compartir»", "Y pégalo en el campo de enlace."),
                ("Añade «Cómo llegar»", "Para que se entienda qué hace el código antes de escanearlo.")],
         faq=[("¿Abre la app de Google Maps?", "Sí, si está instalada; si no, el mapa se abre en el navegador."),
              ("¿Funciona en iPhone?", "Sí. Abre Google Maps si está instalado, o el mapa en el navegador."),
              ("¿Sirve para eventos?", "Sí. Imprímelo en la invitación para que los invitados lleguen sin perderse.")]),
    dict(slug="resenas-google", kind="link", nombre="reseñas de Google", caption="Déjanos tu reseña",
         placeholder="https://g.page/r/…/review",
         titulo="Código QR para pedir reseñas en Google",
         desc="Crea un código QR que abre directamente el formulario de reseñas de tu negocio en Google. Consigue más opiniones de tus clientes.",
         h1="Consigue más reseñas en Google con un código QR.",
         lede="Tus clientes escanean y llegan directo al formulario para dejarte estrellas y un comentario.",
         guia=["En tu Perfil de Empresa de Google, busca la opción «Pedir reseñas» y copia el enlace que te da. Pégalo aquí: el código abrirá directamente la ventana para escribir la reseña.",
               "Colócalo donde el cliente ya está satisfecho: junto a la caja, en la factura, en el empaque o en la mesa al final de la comida."],
         pasos=[("Copia tu enlace de reseñas", "Desde tu Perfil de Empresa de Google, en «Pedir reseñas»."),
                ("Pégalo y personaliza", "Con tu logo y el texto «Déjanos tu reseña»."),
                ("Ponlo a la vista", "En caja, facturas, empaques o mesas.")],
         faq=[("¿Dónde encuentro el enlace para pedir reseñas?", "En tu Perfil de Empresa de Google, en la opción «Pedir reseñas»."),
              ("¿El cliente necesita cuenta de Google?", "Sí, Google pide iniciar sesión para publicar una reseña."),
              ("¿Puedo ofrecer algo a cambio de reseñas?", "Revisa las políticas de Google: no permiten pagar ni incentivar reseñas.")]),
]


def e(s):
    return html.escape(s, quote=True)


def relativizar(src):
    s = src.replace('href="../"', 'href="../../"')  # enlace a Muda, que está un nivel más arriba
    for a, b in [('href="assets/', 'href="../assets/'), ('src="assets/', 'src="../assets/'),
                 ('href="privacidad.html"', 'href="../privacidad.html"'), ('href="./"', 'href="../"'),
                 ('href="#usos"', 'href="../#usos"')]:
        s = s.replace(a, b)
    return s


def pagina(p, plantilla):
    url = f"{BASE}{p['slug']}/"
    s = relativizar(plantilla)
    s = re.sub(r"<title>.*?</title>", f"<title>{e(p['titulo'])} · Cuadra</title>", s, count=1)
    for prop, val in [('name="description"', p['desc']), ('property="og:title"', p['titulo']),
                      ('property="og:description"', p['desc']), ('property="og:url"', url)]:
        s = re.sub(rf'(<meta {prop} content=")[^"]*', lambda m, v=val: m.group(1) + e(v), s, count=1)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, s, count=1)
    ld = [
        {"@context": "https://schema.org", "@type": "WebApplication", "name": f"Cuadra: código QR para {p['nombre']}",
         "url": url, "applicationCategory": "UtilitiesApplication", "operatingSystem": "Cualquiera (navegador)",
         "inLanguage": "es", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "description": p['desc']},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in p['faq']]},
    ]
    s = re.sub(r'<script type="application/ld\+json">.*?</script>',
               '<script type="application/ld+json">\n  ' + json.dumps(ld, ensure_ascii=False, indent=2).replace('\n', '\n  ') + '\n  </script>',
               s, count=1, flags=re.S)
    attrs = f'data-kind="{p["kind"]}" data-caption="{e(p["caption"])}"'
    if p.get('placeholder'):
        attrs += f' data-placeholder="{e(p["placeholder"])}"'
    s = s.replace("<body>", f"<body {attrs}>", 1)
    s = re.sub(r'<h1 id="titulo">.*?</h1>', f'<h1 id="titulo">{e(p["h1"])}</h1>', s, count=1, flags=re.S)
    s = re.sub(r'<p class="lede">.*?</p>', f'<p class="lede">{e(p["lede"])}</p>', s, count=1, flags=re.S)

    otros = [o for o in PAGINAS if o['slug'] != p['slug']]
    faq = "\n".join(f"      <details><summary>{e(q)}</summary><p>{e(r)}</p></details>" for q, r in p['faq'])
    pasos = "\n".join(f"        <li><h3>{e(t)}</h3><p>{e(d)}</p></li>" for t, d in p['pasos'])
    cuerpo = f"""  <div class="content">
    <section class="guide" aria-labelledby="guia-t">
      <h2 id="guia-t">Cómo funciona el código QR para {e(p['nombre'])}</h2>
      {''.join(f'<p>{e(t)}</p>' for t in p['guia'])}
    </section>

    <section class="steps" aria-labelledby="pasos-t">
      <h2 id="pasos-t">Paso a paso</h2>
      <ol>
{pasos}
      </ol>
    </section>

    <section class="faq" id="preguntas" aria-labelledby="faq-t">
      <h2 id="faq-t">Preguntas frecuentes</h2>
{faq}
    </section>

    <section class="related" aria-labelledby="otros-t">
      <h2 id="otros-t">Otros códigos QR</h2>
      <ul>
{chr(10).join(f'        <li><a href="../{o["slug"]}/">QR para {e(o["nombre"])}</a></li>' for o in otros)}
        <li><a href="../">Cualquier enlace o texto</a></li>
      </ul>
    </section>
  </div>
"""
    s = re.sub(r'  <div class="content">.*?\n  </div>\n(?=\n  <footer)', cuerpo, s, count=1, flags=re.S)
    return s


def bloque_indice():
    items = "\n".join(f'        <li><a href="{p["slug"]}/">QR para {e(p["nombre"])}</a></li>' for p in PAGINAS)
    return f"""    <!-- casos:inicio -->
    <section class="related" aria-labelledby="casos-t">
      <h2 id="casos-t">Códigos QR para…</h2>
      <ul>
{items}
      </ul>
    </section>
    <!-- casos:fin -->
"""


def main():
    indice = (RAIZ / "index.html").read_text(encoding="utf-8")
    plantilla = re.sub(r"    <!-- casos:inicio -->.*?<!-- casos:fin -->\n\n?", "", indice, flags=re.S)
    for p in PAGINAS:
        destino = RAIZ / p["slug"] / "index.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(pagina(p, plantilla), encoding="utf-8")
    bloque = bloque_indice()
    if "<!-- casos:inicio -->" in indice:
        indice = re.sub(r"    <!-- casos:inicio -->.*?<!-- casos:fin -->\n", bloque, indice, flags=re.S)
    else:
        indice = indice.replace('    <section class="tips"', bloque + '\n    <section class="tips"', 1)
    (RAIZ / "index.html").write_text(indice, encoding="utf-8")
    print(f"{len(PAGINAS)} páginas generadas:", ", ".join(p["slug"] for p in PAGINAS))


if __name__ == "__main__":
    main()
