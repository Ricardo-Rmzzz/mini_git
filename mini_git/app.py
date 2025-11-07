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
    def __init__(self, nombre="repositorio"):
        self.nombre = nombre
        self.ramas = {}
        self.rama_actual = None
        self.commits = {}
        self.inicializar()

    def inicializar(self):
        # Inicializar repositorio sin commit inicial
        main = Rama("main", None)
        self.ramas["main"] = main
        self.rama_actual = main

    def crear_commit(self, mensaje, autor, archivos):
        nuevo = Commit(mensaje, autor, archivos, self.rama_actual.head)
        if self.rama_actual.head:
            self.rama_actual.head.hijos.append(nuevo)
        self.rama_actual.head = nuevo
        self.commits[nuevo.hash] = nuevo
        return nuevo

    def crear_rama(self, nombre):
        if nombre in self.ramas:
            return False
        # Crear rama completamente independiente sin heredar historial
        self.ramas[nombre] = Rama(nombre, None)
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
        
        if not c_origen or not c_destino:
            return "No se puede hacer merge: una de las ramas no tiene commits."
        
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
                "fecha": actual.fecha,
                "archivos": actual.archivos
            })
            actual = actual.padre
        return commits  # Mostrar desde el más reciente al más antiguo

    def comparar_commits(self, hash1, hash2):
        """Compara dos commits y determina si hay diferencias"""
        if hash1 not in self.commits or hash2 not in self.commits:
            return {"error": "Uno o ambos commits no existen."}
        
        commit1 = self.commits[hash1]
        commit2 = self.commits[hash2]
        
        # Comparar mensajes
        mensaje_diferente = commit1.mensaje != commit2.mensaje
        
        # Comparar autores
        autor_diferente = commit1.autor != commit2.autor
        
        # Comparar archivos
        archivos1 = set(commit1.archivos)
        archivos2 = set(commit2.archivos)
        archivos_diferentes = archivos1 != archivos2
        
        # Determinar si hay diferencias
        hay_diferencias = mensaje_diferente or autor_diferente or archivos_diferentes
        
        diferencias = []
        if mensaje_diferente:
            diferencias.append("Mensaje del commit")
        if autor_diferente:
            diferencias.append("Autor")
        if archivos_diferentes:
            diferencias.append("Archivos")
        
        return {
            "hay_diferencias": hay_diferencias,
            "diferencias": diferencias,
            "commit1": {
                "hash": commit1.hash,
                "mensaje": commit1.mensaje,
                "autor": commit1.autor,
                "fecha": commit1.fecha,
                "archivos": commit1.archivos
            },
            "commit2": {
                "hash": commit2.hash,
                "mensaje": commit2.mensaje,
                "autor": commit2.autor,
                "fecha": commit2.fecha,
                "archivos": commit2.archivos
            }
        }

# Sistema de múltiples repositorios
repositorios = {}
repo_actual = None

# ================= RUTAS ===================
@app.route('/')
def index():
    if repo_actual:
        return render_template('index.html', 
                             ramas=list(repo_actual.ramas.keys()), 
                             rama_actual=repo_actual.rama_actual.nombre,
                             repositorios=list(repositorios.keys()),
                             repo_actual=repo_actual.nombre)
    else:
        return render_template('index.html', 
                             ramas=[], 
                             rama_actual=None,
                             repositorios=list(repositorios.keys()),
                             repo_actual=None)

@app.route('/commit', methods=['POST'])
def commit():
    if not repo_actual:
        return jsonify({"mensaje": "No hay repositorio seleccionado."})
    
    mensaje = request.form['mensaje']
    autor = request.form['autor']
    archivos = []
    
    for f in request.files.getlist('archivos'):
        if f.filename:  # Verificar que el archivo tenga nombre
            # Generar nombre único para evitar sobrescribir archivos
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]  # Incluir milisegundos
            nombre_base, extension = os.path.splitext(f.filename)
            nombre_unico = f"{nombre_base}_{timestamp}{extension}"
            
            path = os.path.join(UPLOAD_FOLDER, nombre_unico)
            f.save(path)
            archivos.append(nombre_unico)
    
    nuevo = repo_actual.crear_commit(mensaje, autor, archivos)
    return jsonify({"hash": nuevo.hash, "mensaje": nuevo.mensaje})

@app.route('/crear_rama', methods=['POST'])
def crear_rama():
    if not repo_actual:
        return jsonify({"mensaje": "No hay repositorio seleccionado."})
    
    nombre = request.form['nombre']
    if repo_actual.crear_rama(nombre):
        return jsonify({"mensaje": f"Rama '{nombre}' creada."})
    return jsonify({"mensaje": "La rama ya existe."})

@app.route('/cambiar_rama', methods=['POST'])
def cambiar_rama():
    if not repo_actual:
        return jsonify({"mensaje": "No hay repositorio seleccionado."})
    
    nombre = request.form['nombre']
    if repo_actual.cambiar_rama(nombre):
        return jsonify({"mensaje": f"Cambiado a la rama '{nombre}'."})
    return jsonify({"mensaje": "Rama no encontrada."})

@app.route('/historial', methods=['GET'])
def historial():
    if not repo_actual:
        return jsonify([])
    
    rama = request.args.get('rama') or repo_actual.rama_actual.nombre
    return jsonify(repo_actual.historial(rama))

@app.route('/merge', methods=['POST'])
def merge():
    if not repo_actual:
        return jsonify({"mensaje": "No hay repositorio seleccionado."})
    
    origen = request.form['origen']
    destino = request.form['destino']
    resultado = repo_actual.merge(origen, destino)
    return jsonify({"mensaje": resultado})

@app.route('/obtener_ramas', methods=['GET'])
def obtener_ramas():
    if repo_actual:
        return jsonify(list(repo_actual.ramas.keys()))
    return jsonify([])

@app.route('/crear_repositorio', methods=['POST'])
def crear_repositorio():
    global repo_actual
    nombre = request.form['nombre']
    if nombre in repositorios:
        return jsonify({"mensaje": "El repositorio ya existe."})
    
    nuevo_repo = Repositorio(nombre)
    repositorios[nombre] = nuevo_repo
    repo_actual = nuevo_repo
    return jsonify({"mensaje": f"Repositorio '{nombre}' creado y seleccionado."})

@app.route('/cambiar_repositorio', methods=['POST'])
def cambiar_repositorio():
    global repo_actual
    nombre = request.form['nombre']
    if nombre not in repositorios:
        return jsonify({"mensaje": "Repositorio no encontrado."})
    
    repo_actual = repositorios[nombre]
    return jsonify({"mensaje": f"Cambiado al repositorio '{nombre}'."})

@app.route('/obtener_repositorios', methods=['GET'])
def obtener_repositorios():
    return jsonify(list(repositorios.keys()))

@app.route('/info_rama', methods=['GET'])
def info_rama():
    if not repo_actual:
        return jsonify({"error": "No hay repositorio seleccionado."})
    
    rama = request.args.get('rama') or repo_actual.rama_actual.nombre
    if rama not in repo_actual.ramas:
        return jsonify({"error": "Rama no encontrada."})
    
    commits = repo_actual.historial(rama)
    return jsonify({
        "nombre": rama,
        "total_commits": len(commits),
        "ultimo_commit": commits[0] if commits else None,
        "es_actual": rama == repo_actual.rama_actual.nombre
    })

@app.route('/comparar_commits', methods=['POST'])
def comparar_commits():
    if not repo_actual:
        return jsonify({"error": "No hay repositorio seleccionado."})
    
    hash1 = request.form['hash1']
    hash2 = request.form['hash2']
    
    if not hash1 or not hash2:
        return jsonify({"error": "Debes proporcionar ambos hashes de commits."})
    
    if hash1 == hash2:
        return jsonify({"error": "No puedes comparar un commit consigo mismo."})
    
    resultado = repo_actual.comparar_commits(hash1, hash2)
    return jsonify(resultado)

if __name__ == '__main__':
    app.run(debug=True)
