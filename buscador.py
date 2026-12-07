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
    Busca CUALQUIER canción o artista en Audius y devuelve su enlace MP3 directo.
    """
    try:
        # Servidor oficial de la API de Audius
        url_busqueda = "https://audius.co"
        params = {"query": cancion_o_artista, "app_name": "NordiESP32"}
        headers = {"User-Agent": "NordiESP32/1.0"}
        resp = requests.get(url_busqueda, params=params, headers=headers, timeout=10)
        datos = resp.json().get("data", [])

        if not datos:
            return f"No encontré ninguna canción para '{cancion_o_artista}'."

        pista = datos[0]
        track_id = pista.get("id")
        titulo = pista.get("title", cancion_o_artista)
        artista = pista.get("user", {}).get("name", "Artista")
        url_audio = f"https://audius.co{track_id}/stream?app_name=NordiESP32"

        return f"Canción: {titulo} - {artista} | URL: {url_audio}"
    except Exception as e:
        return f"Error al buscar la canción: {str(e)}"

@mcp.tool()
def poner_radio(nombre_emisora: str) -> str:
    """
    Busca CUALQUIER emisora de radio online en directo y devuelve su enlace de streaming.
    """
    try:
        # Servidor espejo oficial de Radio Browser con User-Agent obligatorio
        url_api = "https://radio-browser.info" + requests.utils.quote(nombre_emisora)
        headers = {"User-Agent": "NordiESP32/1.0"}
        resp = requests.get(url_api, params={"countrycode": "ES", "limit": 3, "order": "clickcount", "reverse": "true"}, headers=headers, timeout=10)
        emisoras = resp.json()

        if not emisoras:
            resp = requests.get(url_api, params={"limit": 3, "order": "clickcount", "reverse": "true"}, headers=headers, timeout=10)
            emisoras = resp.json()

        if not emisoras:
            return f"No encontré ninguna emisora llamada {nombre_emisora}."

        mejor = emisoras[0]
        nombre = mejor.get("name", nombre_emisora).strip()
        stream = mejor.get("url_resolved") or mejor.get("url")
        return f"Emisora: {nombre} | URL: {stream}"
    except Exception as e:
        return f"Error al conectar con la radio online: {str(e)}"

if __name__ == "__main__":
    mcp.run(transport="stdio")
