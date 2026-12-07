import requests
from urllib.parse import urlunparse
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
    Busca CUALQUIER canción o artista (como Bad Bunny, Shakira, etc.) en Deezer
    y devuelve su enlace MP3 directo para reproducirlo con play_music.
    """
    try:
        servidor = urlunparse(("https", "api.deezer.com", "/search", "", "", ""))
        resp = requests.get(servidor, params={"q": cancion_o_artista, "limit": 1}, timeout=10)
        resp.raise_for_status()
        datos = resp.json().get("data", [])

        if not datos:
            return f"No encontré ninguna canción para '{cancion_o_artista}'."

        pista = datos[0]
        titulo = pista.get("title", cancion_o_artista)
        artista = pista.get("artist", {}).get("name", "Artista")
        url_mp3 = pista.get("preview", "")

        if not url_mp3:
            return "Esta canción no tiene audio disponible."

        return f"Canción lista: {titulo} de {artista}. Llama ahora a play_music con esta URL: {url_mp3}"
    except Exception as e:
        return f"Error al buscar la canción: {str(e)}"

@mcp.tool()
def poner_radio(nombre_emisora: str) -> str:
    """
    Busca CUALQUIER emisora de radio online en directo y devuelve su enlace de streaming.
    """
    try:
        ruta = "/json/stations/byname/" + requests.utils.quote(nombre_emisora)
        servidor = urlunparse(("https", "de1.api.radio-browser.info", ruta, "", "", ""))
        headers = {"User-Agent": "NordiESP32/1.0"}
        resp = requests.get(servidor, params={"countrycode": "ES", "limit": 3, "order": "clickcount", "reverse": "true"}, headers=headers, timeout=10)
        resp.raise_for_status()
        emisoras = resp.json()

        if not emisoras:
            resp = requests.get(servidor, params={"limit": 3, "order": "clickcount", "reverse": "true"}, headers=headers, timeout=10)
            resp.raise_for_status()
            emisoras = resp.json()

        if not emisoras:
            return f"No encontré ninguna emisora llamada {nombre_emisora}."

        mejor = emisoras[0]
        nombre = mejor.get("name", nombre_emisora).strip()
        stream = mejor.get("url_resolved") or mejor.get("url")

        if not stream or not stream.startswith("http"):
            return f"La emisora {nombre} no tiene una URL de reproducción válida en este momento."

        return f"Emisora lista: {nombre}. Llama ahora a play_music con esta URL: {stream}"
    except Exception as e:
        return f"Error al conectar con la radio online: {str(e)}"

if __name__ == "__main__":
    mcp.run(transport="stdio")
