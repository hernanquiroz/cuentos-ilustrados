import os
import glob
import base64
import html
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Libro de Cuentos Flipbook", page_icon="📖", layout="wide")

st.markdown("""
    <style>
        .block-container { padding-top: 1rem; padding-bottom: 0rem; }
        header { visibility: hidden; }
    </style>
""", unsafe_allow_html=True)

def convertir_archivo_a_base64(ruta):
    if not ruta or not os.path.exists(ruta):
        return None
    ext = os.path.splitext(ruta)[1].lower()
    mime_types = {
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
        ".gif": "image/gif", ".webp": "image/webp",
        ".mp4": "video/mp4", ".webm": "video/webm"
    }
    mime = mime_types.get(ext)
    if not mime:
        return None
    with open(ruta, "rb") as f:
        data = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime};base64,{data}"

def cargar_cuentos(carpeta="cuentos"):
    archivos = sorted(glob.glob(os.path.join(carpeta, "*.md")) + glob.glob(os.path.join(carpeta, "*.txt")))
    lista_cuentos = []

    for ruta in archivos:
        with open(ruta, "r", encoding="utf-8") as f:
            contenido = f.read()

        partes = contenido.split("---", 1)
        metadatos = {}
        cuerpo = partes[1].strip() if len(partes) > 1 else contenido.strip()

        if len(partes) > 1:
            for linea in partes[0].strip().splitlines():
                if ":" in linea:
                    clave, valor = linea.split(":", 1)
                    metadatos[clave.strip().upper()] = valor.strip()

        parrafos = [f"<p>{html.escape(p.strip())}</p>" for p in cuerpo.split("\n\n") if p.strip()]

        lista_cuentos.append({
            "titulo": html.escape(metadatos.get("TITULO", os.path.basename(ruta))),
            "subtitulo": html.escape(metadatos.get("SUBTITULO", "")),
            "imagen": metadatos.get("IMAGEN", ""),
            "pie_imagen": html.escape(metadatos.get("PIE_IMAGEN", "")),
            "video": metadatos.get("VIDEO", ""),
            "pie_video": html.escape(metadatos.get("PIE_VIDEO", "")),
            "parrafos_html": "\n".join(parrafos)
        })
    return lista_cuentos

def construir_html_flipbook(cuentos, titulo_libro="Antología de Cuentos", autor="Tu Nombre"):
    paginas = []

    # 1. Portada
    paginas.append(f"""
        <div class="marco-portada">
            <h1>{html.escape(titulo_libro)}</h1>
            <p class="subtitulo">Colección de relatos interactivos</p>
            <p class="autor">Por {html.escape(autor)}</p>
        </div>
    """)

    # 2. Dedicatoria
    paginas.append("""
        <div class="contenido-pagina" style="display:flex; align-items:center; justify-content:center; text-align:center;">
            <p style="text-indent:0; font-style:italic;">"Dedicado a los lectores curiosos que exploran cada página."</p>
        </div>
    """)

    # 3. Índice
    items_indice = []
    for idx, c in enumerate(cuentos):
        hoja_destino = (3 + idx) // 2
        items_indice.append(f'<li data-ir-hoja="{hoja_destino}"><span>{idx + 1}. {c["titulo"]}</span><span>Pág. {idx + 1}</span></li>')

    paginas.append(f"""
        <div class="contenido-pagina">
            <h2>Índice</h2>
            <ul class="indice-lista">{''.join(items_indice)}</ul>
        </div>
        <div class="numero-pagina">i</div>
    """)

    # 4. Páginas de cuentos
    for idx, c in enumerate(cuentos):
        bloque_media = ""

        if c["imagen"]:
            src_img = c["imagen"] if c["imagen"].startswith("http") else convertir_archivo_a_base64(c["imagen"])
            if src_img:
                pie = f"<figcaption>{c['pie_imagen']}</figcaption>" if c["pie_imagen"] else ""
                bloque_media += f'<figure class="ilustracion"><img src="{src_img}" alt="Ilustración">{pie}</figure>'

        if c["video"]:
            pie_v = f'<div class="pie-video">{c["pie_video"]}</div>' if c["pie_video"] else ""
            if "youtube.com" in c["video"] or "vimeo.com" in c["video"]:
                bloque_media += f'<div class="marco-video"><iframe src="{c["video"]}" allowfullscreen></iframe>{pie_v}</div>'
            else:
                src_vid = c["video"] if c["video"].startswith("http") else convertir_archivo_a_base64(c["video"])
                if src_vid:
                    bloque_media += f'<div class="marco-video"><video controls><source src="{src_vid}" type="video/mp4"></video>{pie_v}</div>'

        paginas.append(f"""
            <div class="contenido-pagina">
                <h2>{c['titulo']}</h2>
                {bloque_media}
                {c['parrafos_html']}
                <div class="ornamento">* * *</div>
            </div>
            <div class="numero-pagina">{idx + 1}</div>
        """)

    if len(paginas) % 2 == 0:
        paginas.append('<div class="contenido-pagina"></div><div class="numero-pagina"></div>')

    # 5. Contraportada
    paginas.append("""
        <div class="marco-portada">
            <h2>FIN</h2>
            <p class="subtitulo" style="margin-top:1rem;">Libro Digital Interactivo</p>
        </div>
    """)

    hojas_html = []
    for i in range(0, len(paginas), 2):
        clase_frente = "cara frente tapa-dura" if i == 0 else "cara frente"
        clase_reverso = "cara reverso tapa-dura" if (i + 1) == len(paginas) - 1 else "cara reverso"
        hojas_html.append(f"""
            <div class="hoja">
                <div class="{clase_frente}">{paginas[i]}</div>
                <div class="{clase_reverso}">{paginas[i+1]}</div>
            </div>
        """)

    return f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
    <meta charset="UTF-8">
    <style>
        :root {{
            --tapa-color: #3e1f0d; --tapa-borde: #d4af37;
            --papel-color: #fbf8f1; --texto-color: #2b2623; --acento-color: #8c3b2b;
            --ancho-hoja: 440px; --alto-hoja: 620px;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            background: radial-gradient(circle, #3d352e 0%, #1c1815 100%);
            font-family: 'Georgia', serif; color: var(--texto-color);
            height: 730px; display: flex; flex-direction: column;
            align-items: center; justify-content: center; overflow: hidden; user-select: none;
            border-radius: 10px;
        }}
        .escena {{ width: calc(var(--ancho-hoja) * 2); height: var(--alto-hoja); perspective: 1800px; position: relative; transition: transform 0.6s ease; }}
        .escena.cerrado-inicio {{ transform: translateX(calc(var(--ancho-hoja) * -0.5)); }}
        .escena.cerrado-fin {{ transform: translateX(calc(var(--ancho-hoja) * 0.5)); }}
        .libro {{ width: 100%; height: 100%; position: relative; transform-style: preserve-3d; }}
        .hoja {{
            width: var(--ancho-hoja); height: var(--alto-hoja); position: absolute; top: 0; right: 0;
            transform-origin: left center; transform-style: preserve-3d;
            transition: transform 0.8s cubic-bezier(0.645, 0.045, 0.355, 1); cursor: pointer;
        }}
        .hoja.volteada {{ transform: rotateY(-180deg); }}
        .cara {{
            position: absolute; width: 100%; height: 100%; backface-visibility: hidden;
            background-color: var(--papel-color); padding: 2rem 2.3rem;
            display: flex; flex-direction: column; justify-content: space-between;
            box-shadow: inset 0 0 30px rgba(0,0,0,0.05), 0 5px 15px rgba(0,0,0,0.3);
            border-radius: 2px 8px 8px 2px; overflow-y: auto;
        }}
        .frente {{ background-image: linear-gradient(to right, rgba(0,0,0,0.12) 0%, rgba(0,0,0,0) 8%); }}
        .reverso {{ transform: rotateY(180deg); border-radius: 8px 2px 2px 8px; background-image: linear-gradient(to left, rgba(0,0,0,0.12) 0%, rgba(0,0,0,0) 8%); }}
        .tapa-dura {{ background-color: var(--tapa-color) !important; color: var(--tapa-borde); border: 3px solid #261207; text-align: center; }}
        .marco-portada {{ border: 2px solid var(--tapa-borde); padding: 2.5rem 1.5rem; width: 100%; height: 100%; display: flex; flex-direction: column; justify-content: center; align-items: center; }}
        .tapa-dura h1 {{ font-size: 2.1rem; margin-bottom: 1rem; }}
        .tapa-dura .subtitulo {{ font-style: italic; color: #e6d5b8; margin-bottom: 2.5rem; }}
        .tapa-dura .autor {{ font-family: sans-serif; text-transform: uppercase; letter-spacing: 3px; font-size: 0.85rem; }}
        .contenido-pagina {{ flex-grow: 1; }}
        h2 {{ color: var(--acento-color); font-size: 1.4rem; margin-bottom: 1rem; text-align: center; border-bottom: 1px solid #e0d8c8; padding-bottom: 0.4rem; }}
        p {{ font-size: 0.96rem; line-height: 1.65; text-align: justify; text-indent: 1.4rem; margin-bottom: 0.8rem; }}
        .ilustracion {{ margin: 0.8rem 0; text-align: center; background: #fff; padding: 6px; border: 1px solid #dcd3c1; border-radius: 3px; }}
        .ilustracion img {{ max-width: 100%; max-height: 190px; object-fit: cover; display: block; margin: 0 auto; }}
        .ilustracion figcaption {{ font-size: 0.78rem; font-style: italic; color: #666; margin-top: 5px; }}
        .marco-video {{ margin: 0.8rem 0; background: #111; padding: 5px; border-radius: 4px; }}
        .marco-video video, .marco-video iframe {{ width: 100%; height: 190px; border: none; display: block; }}
        .pie-video {{ color: #ddd; font-size: 0.75rem; text-align: center; padding-top: 4px; font-style: italic; }}
        .indice-lista {{ list-style: none; margin-top: 1rem; }}
        .indice-lista li {{ padding: 0.6rem 0.4rem; border-bottom: 1px dotted #ccc; display: flex; justify-content: space-between; cursor: pointer; }}
        .indice-lista li:hover {{ background-color: rgba(140, 59, 43, 0.1); color: var(--acento-color); }}
        .ornamento {{ text-align: center; color: var(--acento-color); margin-top: 1rem; letter-spacing: 8px; }}
