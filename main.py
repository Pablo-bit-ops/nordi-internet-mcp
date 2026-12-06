import os
from fastmcp import FastMCP
from ddgs import DDGS

# Creamos el servidor MCP para Nordi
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

if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", 8000))
    # Arrancamos el servidor en modo SSE compatible con xiaozhi.me y Render
    mcp.run(transport="sse", host="0.0.0.0", port=puerto)
