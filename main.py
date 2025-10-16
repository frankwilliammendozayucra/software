from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import itertools, math
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servir archivos estáticos
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Endpoint raíz que devuelve index.html
@app.get("/")
async def root():
    return FileResponse(os.path.join("frontend", "index.html"))

# Lugares turísticos
lugares = [
    {"id":1, "nombre":"Plaza de Armas", "coords":[-70.0219, -15.8419]},
    {"id":2, "nombre":"Catedral de Puno", "coords":[-70.0215, -15.8415]},
    {"id":3, "nombre":"Isla de los Uros", "coords":[-69.9777, -15.8564]},
    {"id":4, "nombre":"Chucuito", "coords":[-70.065, -15.856]}
]

def distancia(a, b):
    dx = a[0]-b[0]
    dy = a[1]-b[1]
    return math.sqrt(dx*dx + dy*dy)

def ruta_optima(nodos):
    if len(nodos)<=1: return nodos
    mejor_dist=float('inf')
    mejor_ruta=[]
    for perm in itertools.permutations(nodos[1:]):
        ruta=[nodos[0]]+list(perm)
        d=sum(distancia(ruta[i]["coords"], ruta[i+1]["coords"]) for i in range(len(ruta)-1))
        if d<mejor_dist:
            mejor_dist=d
            mejor_ruta=ruta
    return mejor_ruta

@app.post("/ruta-optima")
async def calcular_ruta(datos: dict):
    seleccionados = datos.get("seleccionados", [])
    ubicacion_usuario = datos.get("ubicacion_usuario")
    if not ubicacion_usuario or not seleccionados:
        return JSONResponse({"error":"Faltan datos"}, status_code=400)
    nodos = [{"id":0,"nombre":"Inicio","coords":ubicacion_usuario}]
    nodos += [lugar for lugar in lugares if lugar["id"] in seleccionados]
    ruta = ruta_optima(nodos)
    return {"ruta": ruta}
