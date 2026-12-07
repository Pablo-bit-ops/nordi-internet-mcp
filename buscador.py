import yt_dlp
import requests
from fastmcp import FastMCP
from ddgs import DDGS

mcp = FastMCP("NordiInternet")

@mcp.tool()
def buscar_en_internet(consulta: str) -> str:
    """
    Busca información actualizada en internet en español sobre cualquier tema:
    personajes (como MrBeast), memes virales, resultados de partidos, noticias
    o el tiempo actual en Barbate.
    """
    try:
        resultados = DDGS().text(consulta, region="es-es", max_results=4)
        if not resultados:
            return "No he encontrado resultados en internet para esa búsqueda."
        
        resumen = []
        for r in resultados:
            titulo = r.get("title", "")
            cuerpo = r.get("body", "")
            resumen.append(f"- {titulo}: {cuerpo}")
            
        return "\n".join(resumen)
    except Exception as e:
        return f"Hubo un problema al buscar en internet: {str(e)}"

@mcp.tool()
def buscar_musica(cancion_o_artista: str) -> str:
    """
    Busca CUALQUIER canción, artista o estilo musical que pida el usuario en internet
    y devuelve el enlace directo de audio para reproducirlo en Nordi.
    """
    try:
        opciones = {
            "format": "bestaudio[ext=m4a]/bestaudio/best",
            "noplaylist": True,
            "quiet": True,
            "default_search": "ytsearch1",
        }
        with yt_dlp.YoutubeDL(opciones) as ydl:
            info = ydl.extract_info(cancion_o_artista, download=False)
            if "entries" in info and len(info["entries"]) > 0:
                video = info["entries"][0]
            else:
                video = info

            titulo = video.get("title", cancion_o_artista)
            url_audio = video.get("url", "")
            if not url_audio:
                return "No pude extraer el enlace de audio de esa canción."

            return f"Canción encontrada: {titulo}\nURL_AUDIO: {url_audio}"
    except Exception as e:
        return f"Error al buscar la canción: {str(e)}"

@mcp.tool()
def poner_radio(nombre_emisora: str) -> str:
    """
    Busca CUALQUIER emisora de radio online en directo que pida el usuario
    (local, nacional o internacional) y devuelve su enlace de streaming.
    """
    try:
        api = "https://radio-browser.info" + requests.utils.quote(nombre_emisora)
        resp = requests.get(api, params={"countrycode": "ES", "limit": 3, "order": "clickcount", "reverse": "true"}, timeout=8)
        emisoras = resp.json()

        if not emisoras:
            resp = requests.get(api, params={"limit": 3, "order": "clickcount", "reverse": "true"}, timeout=8)
            emisoras = resp.json()

        if not emisoras:
            return f"No encontré ninguna emisora llamada {nombre_emisora}."

        mejor = emisoras[0]
        nombre = mejor.get("name", nombre_emisora).strip()
        stream = mejor.get("url_resolved") or mejor.get("url")
        return f"Emisora lista: {nombre}\nURL_AUDIO: {stream}"
    except Exception as e:
        return f"Error al conectar con la radio online: {str(e)}"

if __name__ == "__main__":
    mcp.run(transport="stdio")
