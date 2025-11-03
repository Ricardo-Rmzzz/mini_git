from flask import Flask, render_template, request, jsonify
import hashlib
from datetime import datetime
import os

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ================= CLASES ===================
class Commit:
    def __init__(self, mensaje, autor, archivos, padre=None):
        self.mensaje = mensaje
        self.autor = autor
        self.fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.padre = padre
        self.archivos = archivos  # lista de nombres de archivos
        self.hash = hashlib.sha1(f"{mensaje}{autor}{self.fecha}".encode()).hexdigest()[:10]
        self.hijos = []

class Rama:
    def __init__(self, nombre, head):
        self.nombre = nombre
        self.head = head

class Repositorio:
    def __init__(self):
        self.ramas = {}
        self.rama_actual = None
        self.commits = {}
        self.inicializar()

    def inicializar(self):
        commit_inicial = Commit("Commit inicial", "Sistema", [])
        self.commits[commit_inicial.hash] = commit_inicial
        master = Rama("master", commit_inicial)
        self.ramas["master"] = master
        self.rama_actual = master

    def crear_commit(self, mensaje, autor, archivos):
        nuevo = Commit(mensaje, autor, archivos, self.rama_actual.head)
        self.rama_actual.head.hijos.append(nuevo)
        self.rama_actual.head = nuevo
        self.commits[nuevo.hash] = nuevo
        return nuevo

    def crear_rama(self, nombre):
        if nombre in self.ramas:
            return False
        self.ramas[nombre] = Rama(nombre, self.rama_actual.head)
        return True

    def cambiar_rama(self, nombre):
        if nombre not in self.ramas:
            return False
        self.rama_actual = self.ramas[nombre]
        return True

    def merge(self, origen, destino):
        if origen not in self.ramas or destino not in self.ramas:
            return "Una de las ramas no existe."
        c_origen = self.ramas[origen].head
        c_destino = self.ramas[destino].head
        if c_origen.hash == c_destino.hash:
            return "No hay cambios para fusionar."
        merge_commit = Commit(
            f"Merge {origen} -> {destino}",
            "Sistema",
            c_origen.archivos + c_destino.archivos,
            padre=c_destino
        )
        c_destino.hijos.append(merge_commit)
        self.ramas[destino].head = merge_commit
        self.commits[merge_commit.hash] = merge_commit
        return f"Merge completado: {origen} -> {destino}"

    def historial(self, rama):
        if rama not in self.ramas:
            return []
        commits = []
        actual = self.ramas[rama].head
        while actual:
            commits.append({
                "hash": actual.hash,
                "mensaje": actual.mensaje,
                "autor": actual.autor,
                "fecha": actual.fecha
            })
            actual = actual.padre
        return commits[::-1]  # Mostrar desde el inicial

repo = Repositorio()

# ================= RUTAS ===================
@app.route('/')
def index():
    return render_template('index.html', ramas=list(repo.ramas.keys()), rama_actual=repo.rama_actual.nombre)

@app.route('/commit', methods=['POST'])
def commit():
    mensaje = request.form['mensaje']
    autor = request.form['autor']
    archivos = []
    for f in request.files.getlist('archivos'):
        path = os.path.join(UPLOAD_FOLDER, f.filename)
        f.save(path)
        archivos.append(f.filename)
    nuevo = repo.crear_commit(mensaje, autor, archivos)
    return jsonify({"hash": nuevo.hash, "mensaje": nuevo.mensaje})

@app.route('/crear_rama', methods=['POST'])
def crear_rama():
    nombre = request.form['nombre']
    if repo.crear_rama(nombre):
        return jsonify({"mensaje": f"Rama '{nombre}' creada."})
    return jsonify({"mensaje": "La rama ya existe."})

@app.route('/cambiar_rama', methods=['POST'])
def cambiar_rama():
    nombre = request.form['nombre']
    if repo.cambiar_rama(nombre):
        return jsonify({"mensaje": f"Cambiado a la rama '{nombre}'."})
    return jsonify({"mensaje": "Rama no encontrada."})

@app.route('/historial', methods=['GET'])
def historial():
    rama = request.args.get('rama') or repo.rama_actual.nombre
    return jsonify(repo.historial(rama))

@app.route('/merge', methods=['POST'])
def merge():
    origen = request.form['origen']
    destino = request.form['destino']
    resultado = repo.merge(origen, destino)
    return jsonify({"mensaje": resultado})

@app.route('/obtener_ramas', methods=['GET'])
def obtener_ramas():
    return jsonify(list(repo.ramas.keys()))

if __name__ == '__main__':
    app.run(debug=True)
