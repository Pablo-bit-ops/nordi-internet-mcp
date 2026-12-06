import asyncio
import json
import os
import subprocess
import sys
import websockets
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading

# Servidor web mínimo para que Render gratuito no cierre el servicio por falta de puerto
class SaludHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Nordi MCP conectado y activo")

def arrancar_web():
    puerto = int(os.environ.get("PORT", 8000))
    HTTPServer(("0.0.0.0", puerto), SaludHandler).serve_forever()

async def puente_mcp():
    endpoint = os.environ.get("MCP_ENDPOINT")
    if not endpoint:
        print("ERROR: Falta la variable MCP_ENDPOINT en Render.")
        return

    while True:
        try:
            print("Conectando con xiaozhi.me...")
            async with websockets.connect(endpoint, ping_interval=20, ping_timeout=20) as ws:
                print("¡Conectado a Nordi en xiaozhi.me!")
                proceso = await asyncio.create_subprocess_exec(
                    sys.executable, "buscador.py",
                    stdin=asyncio.subprocess.PIPE,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=sys.stderr
                )

                async def de_ws_a_proceso():
                    async for mensaje in ws:
                        proceso.stdin.write((mensaje + "\n").encode())
                        await proceso.stdin.drain()

                async def de_proceso_a_ws():
                    while True:
                        linea = await proceso.stdout.readline()
                        if not linea:
                            break
                        await ws.send(linea.decode().strip())

                await asyncio.gather(de_ws_a_proceso(), de_proceso_a_ws())
        except Exception as e:
            print(f"Reconectando en 5s tras error: {e}")
            await asyncio.sleep(5)

if __name__ == "__main__":
    threading.Thread(target=arrancar_web, daemon=True).start()
    asyncio.run(puente_mcp())
