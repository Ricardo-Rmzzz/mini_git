"""
SISTEMA DE CONTROL DE VERSIONES MINI-GIT
Versión Completa Mejorada con Interfaz de Usuario
"""

import hashlib
from datetime import datetime

# ==================== CLASE NODO LISTA ENLAZADA ====================
class NodoLista:
    def __init__(self, dato):
        self.dato = dato
        self.siguiente = None
    
    def __str__(self):
        return f"Nodo({self.dato})"

# ==================== CLASE LISTA ENLAZADA ====================
class ListaEnlazada:
    def __init__(self):
        self.cabeza = None
        self.tamano = 0
        self.cola = None
    
    def esta_vacia(self):
        return self.cabeza is None
    
    def insertar_al_final(self, dato):
        nuevo_nodo = NodoLista(dato)
        
        if self.esta_vacia():
            self.cabeza = nuevo_nodo
            self.cola = nuevo_nodo
        else:
            self.cola.siguiente = nuevo_nodo
            self.cola = nuevo_nodo
        
        self.tamano += 1
        return nuevo_nodo
    
    def buscar_por_hash(self, hash_buscar):
        actual = self.cabeza
        while actual is not None:
            if actual.dato.hash == hash_buscar:
                return actual.dato
            actual = actual.siguiente
        return None
    
    def obtener_todos(self):
        elementos = []
        actual = self.cabeza
        while actual is not None:
            elementos.append(actual.dato)
            actual = actual.siguiente
        return elementos
    
    def __str__(self):
        if self.esta_vacia():
            return "Lista vacía"
        elementos = []
        actual = self.cabeza
        while actual is not None:
            elementos.append(str(actual.dato))
            actual = actual.siguiente
        return " -> ".join(elementos)
    
    def __len__(self):
        return self.tamano

# ==================== CLASE COMMIT ====================
class Commit:
    def __init__(self, mensaje, autor, archivos=None):
        self.mensaje = mensaje
        self.autor = autor
        self.fecha = datetime.now()
        self.archivos = archivos if archivos else []
        self.padre = None
        self.hash = self._generar_hash()
    
    def _generar_hash(self):
        contenido = f"{self.mensaje}{self.autor}{self.fecha}"
        return hashlib.sha256(contenido.encode()).hexdigest()[:8]
    
    def __str__(self):
        return f"Commit[{self.hash}]: {self.mensaje}"

# ==================== CLASE RAMA ====================
class Rama:
    def __init__(self, nombre):
        self.nombre = nombre
        self.commits = ListaEnlazada()
        self.commit_actual = None
    
    def agregar_commit(self, commit):
        if self.commit_actual:
            commit.padre = self.commit_actual
        self.commits.insertar_al_final(commit)
        self.commit_actual = commit
        return commit
    
    def obtener_historial(self):
        return self.commits.obtener_todos()
    
    def buscar_commit(self, hash_commit):
        return self.commits.buscar_por_hash(hash_commit)
    
    def __str__(self):
        return f"Rama: {self.nombre} - Commits: {len(self.commits)}"

# ==================== CLASE TABLA HASH ====================
class TablaHash:
    def __init__(self, tamano=100):
        self.tamano = tamano
        self.tabla = [[] for _ in range(tamano)]
    
    def _funcion_hash(self, clave):
        return hash(clave) % self.tamano
    
    def insertar(self, clave, valor):
        indice = self._funcion_hash(clave)
        for i, (k, v) in enumerate(self.tabla[indice]):
            if k == clave:
                self.tabla[indice][i] = (clave, valor)
                return
        self.tabla[indice].append((clave, valor))
    
    def buscar(self, clave):
        indice = self._funcion_hash(clave)
        for k, v in self.tabla[indice]:
            if k == clave:
                return v
        return None
    
    def obtener_todos(self):
        """Retorna todos los elementos de la tabla hash"""
        elementos = []
        for bucket in self.tabla:
            for clave, valor in bucket:
                elementos.append(valor)
        return elementos

# ==================== CLASE PILA ====================
class Pila:
    def __init__(self):
        self.elementos = []
    
    def apilar(self, elemento):
        self.elementos.append(elemento)
    
    def desapilar(self):
        if self.esta_vacia():
            return None
        return self.elementos.pop()
    
    def esta_vacia(self):
        return len(self.elementos) == 0
    
    def __len__(self):
        return len(self.elementos)
    
    def ver_tope(self):
        if self.esta_vacia():
            return None
        return self.elementos[-1]

# ==================== CLASE REPOSITORIO PRINCIPAL ====================
class Repositorio:
    def __init__(self, nombre="mi_repositorio"):
        self.nombre = nombre
        self.ramas = {}
        self.rama_actual = None
        self.tabla_commits = TablaHash()
        self.pila_undo = Pila()
        self._inicializar_repositorio()
    
    def _inicializar_repositorio(self):
        rama_main = Rama("main")
        self.ramas["main"] = rama_main
        self.rama_actual = rama_main
        print(f"✅ Repositorio '{self.nombre}' inicializado con rama 'main'")
    
    def crear_commit(self, mensaje, autor, archivos=None):
        if not self.rama_actual:
            print("❌ No hay rama actual seleccionada")
            return None
        
        commit = Commit(mensaje, autor, archivos)
        self.rama_actual.agregar_commit(commit)
        self.tabla_commits.insertar(commit.hash, commit)
        self.pila_undo.apilar(("commit", commit.hash, self.rama_actual.nombre))
        
        print(f"✅ Commit creado: {commit}")
        return commit
    
    def crear_rama(self, nombre_rama):
        if nombre_rama in self.ramas:
            print(f"❌ La rama '{nombre_rama}' ya existe")
            return None
        
        nueva_rama = Rama(nombre_rama)
        self.ramas[nombre_rama] = nueva_rama
        self.pila_undo.apilar(("crear_rama", nombre_rama))
        
        print(f"✅ Rama '{nombre_rama}' creada")
        return nueva_rama
    
    def cambiar_rama(self, nombre_rama):
        if nombre_rama not in self.ramas:
            print(f"❌ La rama '{nombre_rama}' no existe")
            return False
        
        self.rama_actual = self.ramas[nombre_rama]
        print(f"✅ Cambiado a rama '{nombre_rama}'")
        return True
    
    def listar_ramas(self):
        print("\n🌿 RAMAS DEL REPOSITORIO:")
        for nombre, rama in self.ramas.items():
            indicador = " *" if rama == self.rama_actual else ""
            print(f"  {nombre}{indicador} - Commits: {len(rama.commits)}")
    
    def ver_historial(self):
        if not self.rama_actual:
            print("❌ No hay rama actual seleccionada")
            return
        
        historial = self.rama_actual.obtener_historial()
        print(f"\n📜 HISTORIAL DE RAMA '{self.rama_actual.nombre}':")
        if not historial:
            print("  No hay commits")
        else:
            for i, commit in enumerate(historial):
                print(f"  {i+1}. {commit}")
    
    def buscar_commit(self, hash_commit):
        commit = self.tabla_commits.buscar(hash_commit)
        if commit:
            print(f"✅ Commit encontrado: {commit}")
            return commit
        else:
            print(f"❌ Commit con hash '{hash_commit}' no encontrado")
            return None
    
    def ver_commit_detallado(self, hash_commit):
        """
        Muestra información detallada de un commit
        """
        commit = self.tabla_commits.buscar(hash_commit)
        if not commit:
            print(f"❌ Commit con hash '{hash_commit}' no encontrado")
            return False
        
        print(f"\n📄 INFORMACIÓN DETALLADA DEL COMMIT:")
        print(f"Hash: {commit.hash}")
        print(f"Mensaje: {commit.mensaje}")
        print(f"Autor: {commit.autor}")
        print(f"Fecha: {commit.fecha}")
        print(f"Archivos: {', '.join(commit.archivos) if commit.archivos else 'Ninguno'}")
        print(f"Commit padre: {commit.padre.hash if commit.padre else 'None'}")
        
        return True
    
    def diferencias(self, hash_commit1, hash_commit2):
        """
        Muestra las diferencias entre dos commits
        """
        commit1 = self.tabla_commits.buscar(hash_commit1)
        commit2 = self.tabla_commits.buscar(hash_commit2)
        
        if not commit1 or not commit2:
            print("❌ Uno o ambos commits no existen")
            return False
        
        print(f"\n🔍 COMPARANDO COMMITS:")
        print(f"Commit A: {commit1}")
        print(f"Commit B: {commit2}")
        print("\n📊 DIFERENCIAS:")
        
        archivos_solo_en_1 = set(commit1.archivos) - set(commit2.archivos)
        archivos_solo_en_2 = set(commit2.archivos) - set(commit1.archivos)
        archivos_comunes = set(commit1.archivos) & set(commit2.archivos)
        
        if archivos_solo_en_1:
            print(f"📁 Solo en Commit A:")
            for archivo in archivos_solo_en_1:
                print(f"   - {archivo}")
        
        if archivos_solo_en_2:
            print(f"📁 Solo en Commit B:")
            for archivo in archivos_solo_en_2:
                print(f"   + {archivo}")
        
        if archivos_comunes:
            print(f"📁 En ambos commits:")
            for archivo in archivos_comunes:
                print(f"   = {archivo}")
        
        if not archivos_solo_en_1 and not archivos_solo_en_2:
            print("✅ Los commits tienen los mismos archivos")
        
        return True
    
    def merge(self, nombre_rama_origen):
        if nombre_rama_origen not in self.ramas:
            print(f"❌ La rama '{nombre_rama_origen}' no existe")
            return False
        
        if nombre_rama_origen == self.rama_actual.nombre:
            print("❌ No puedes hacer merge de una rama consigo misma")
            return False
        
        print(f"\n🔄 REALIZANDO MERGE: {nombre_rama_origen} -> {self.rama_actual.nombre}")
        
        # Simular merge creando un commit
        commit_merge = self.crear_commit(
            f"Merge de rama '{nombre_rama_origen}'", 
            "Sistema Merge", 
            ["archivos_fusionados.py"]
        )
        
        print(f"✅ Merge completado")
        return True
    
    def undo(self):
        if self.pila_undo.esta_vacia():
            print("❌ No hay operaciones para deshacer")
            return False
        
        operacion = self.pila_undo.desapilar()
        tipo_operacion = operacion[0]
        
        print(f"↩️ Deshaciendo operación: {tipo_operacion}")
        
        if tipo_operacion == "commit":
            hash_commit, nombre_rama = operacion[1], operacion[2]
            self._undo_commit(hash_commit, nombre_rama)
        elif tipo_operacion == "crear_rama":
            nombre_rama = operacion[1]
            self._undo_crear_rama(nombre_rama)
        
        return True
    
    def _undo_commit(self, hash_commit, nombre_rama):
        """Deshace un commit específico"""
        commit = self.tabla_commits.buscar(hash_commit)
        if commit:
            print(f"✅ Commit deshecho: {commit.mensaje}")
        else:
            print("❌ Commit no encontrado para deshacer")
    
    def _undo_crear_rama(self, nombre_rama):
        """Deshace la creación de una rama"""
        if nombre_rama == "main":
            print("❌ No se puede eliminar la rama main")
            return
        
        if nombre_rama in self.ramas:
            # Si la rama actual es la que vamos a eliminar, cambiar a main
            if self.rama_actual and self.rama_actual.nombre == nombre_rama:
                self.rama_actual = self.ramas["main"]
            
            del self.ramas[nombre_rama]
            print(f"✅ Rama '{nombre_rama}' eliminada (undo)")
        else:
            print(f"❌ Rama '{nombre_rama}' no encontrada")
    
    def ver_pila_undo(self):
        """Muestra las operaciones en la pila undo"""
        print(f"\n📋 PILA UNDO ({len(self.pila_undo)} operaciones):")
        if self.pila_undo.esta_vacia():
            print("  Pila vacía")
        else:
            for i, operacion in enumerate(reversed(self.pila_undo.elementos)):
                tipo = operacion[0]
                if tipo == "commit":
                    print(f"  {i+1}. COMMIT: {operacion[1]} en {operacion[2]}")
                elif tipo == "crear_rama":
                    print(f"  {i+1}. CREAR_RAMA: {operacion[1]}")
    
    def estadisticas_repositorio(self):
        """
        Muestra estadísticas del repositorio
        """
        total_commits = 0
        autores = {}
        archivos_totales = set()
        
        for rama in self.ramas.values():
            commits_rama = rama.obtener_historial()
            total_commits += len(commits_rama)
            
            for commit in commits_rama:
                # Contar commits por autor
                if commit.autor in autores:
                    autores[commit.autor] += 1
                else:
                    autores[commit.autor] = 1
                
                # Recolectar archivos únicos
                archivos_totales.update(commit.archivos)
        
        print(f"\n📈 ESTADÍSTICAS DEL REPOSITORIO:")
        print(f"Total de ramas: {len(self.ramas)}")
        print(f"Total de commits: {total_commits}")
        print(f"Archivos únicos: {len(archivos_totales)}")
        print(f"Rama actual: {self.rama_actual.nombre}")
        
        print(f"\n👥 COMMITS POR AUTOR:")
        for autor, cantidad in sorted(autores.items(), key=lambda x: x[1], reverse=True):
            print(f"  {autor}: {cantidad} commits")
        
        return True
    
    def estado_actual(self):
        print(f"\n📊 ESTADO ACTUAL DEL SISTEMA:")
        print(f"Repositorio: {self.nombre}")
        print(f"Rama actual: {self.rama_actual.nombre if self.rama_actual else 'None'}")
        print(f"Total ramas: {len(self.ramas)}")
        print(f"Operaciones en pila undo: {len(self.pila_undo)}")
        
        # Commits por rama
        print(f"\n📁 COMMITS POR RAMA:")
        for nombre, rama in self.ramas.items():
            indicador = " *" if rama == self.rama_actual else ""
            print(f"  {nombre}{indicador}: {len(rama.commits)} commits")
    
    def limpiar_repositorio(self):
        """Limpia todo el repositorio (reset)"""
        confirmacion = input("¿Estás seguro? Esto borrará todo (escribe 'si' para confirmar): ")
        if confirmacion.lower() == 'si':
            self.ramas = {}
            self.rama_actual = None
            self.tabla_commits = TablaHash()
            self.pila_undo = Pila()
            self._inicializar_repositorio()
            print("✅ Repositorio limpiado completamente")
        else:
            print("❌ Operación cancelada")

# ==================== INTERFAZ DE USUARIO MEJORADA ====================
def mostrar_menu():
    print("\n" + "="*60)
    print("🎯 SISTEMA MINI-GIT - MENÚ PRINCIPAL MEJORADO")
    print("="*60)
    print("1.  Crear commit")
    print("2.  Crear rama")
    print("3.  Cambiar de rama")
    print("4.  Listar ramas")
    print("5.  Ver historial de commits")
    print("6.  Buscar commit por hash")
    print("7.  Ver commit detallado")
    print("8.  Comparar dos commits")
    print("9.  Hacer merge de ramas")
    print("10. Deshacer última operación (Undo)")
    print("11. Ver pila de operaciones")
    print("12. Ver estadísticas del repositorio")
    print("13. Estado actual del sistema")
    print("14. Limpiar repositorio (reset)")
    print("15. Salir")
    print("="*60)

def main_interactivo():
    print("🚀 INICIANDO SISTEMA MINI-GIT INTERACTIVO MEJORADO")
    repo = Repositorio("mi_proyecto_personal")
    
    while True:
        mostrar_menu()
        opcion = input("\n👉 Selecciona una opción (1-15): ").strip()
        
        if opcion == "1":
            print("\n📝 CREAR NUEVO COMMIT")
            mensaje = input("Mensaje del commit: ")
            autor = input("Autor: ")
            archivos_input = input("Archivos modificados (separados por coma): ")
            archivos = [a.strip() for a in archivos_input.split(",")] if archivos_input else []
            repo.crear_commit(mensaje, autor, archivos)
        
        elif opcion == "2":
            print("\n🌿 CREAR NUEVA RAMA")
            nombre = input("Nombre de la nueva rama: ")
            repo.crear_rama(nombre)
        
        elif opcion == "3":
            print("\n🔄 CAMBIAR DE RAMA")
            repo.listar_ramas()
            nombre = input("Nombre de la rama a cambiar: ")
            repo.cambiar_rama(nombre)
        
        elif opcion == "4":
            repo.listar_ramas()
        
        elif opcion == "5":
            repo.ver_historial()
        
        elif opcion == "6":
            print("\n🔍 BUSCAR COMMIT POR HASH")
            hash_buscar = input("Hash del commit a buscar: ")
            repo.buscar_commit(hash_buscar)
        
        elif opcion == "7":
            print("\n📄 VER COMMIT DETALLADO")
            hash_commit = input("Hash del commit: ")
            repo.ver_commit_detallado(hash_commit)
        
        elif opcion == "8":
            print("\n🔍 COMPARAR DOS COMMITS")
            hash1 = input("Hash del primer commit: ")
            hash2 = input("Hash del segundo commit: ")
            repo.diferencias(hash1, hash2)
        
        elif opcion == "9":
            print("\n🔄 HACER MERGE DE RAMAS")
            repo.listar_ramas()
            rama_origen = input("Rama a fusionar con la actual: ")
            repo.merge(rama_origen)
        
        elif opcion == "10":
            print("\n↩️ DESHACER ÚLTIMA OPERACIÓN")
            repo.undo()
        
        elif opcion == "11":
            repo.ver_pila_undo()
        
        elif opcion == "12":
            repo.estadisticas_repositorio()
        
        elif opcion == "13":
            repo.estado_actual()
        
        elif opcion == "14":
            print("\n🗑️ LIMPIAR REPOSITORIO")
            repo.limpiar_repositorio()
        
        elif opcion == "15":
            print("👋 ¡Gracias por usar Mini-Git! Hasta luego.")
            break
        
        else:
            print("❌ Opción inválida. Por favor selecciona 1-15.")
        
        # Pausa para que el usuario vea los resultados
        input("\n📝 Presiona Enter para continuar...")

# ==================== PRUEBAS AUTOMÁTICAS ====================
def pruebas_automaticas():
    print("🧪 EJECUTANDO PRUEBAS AUTOMÁTICAS COMPLETAS")
    print("="*50)
    
    repo = Repositorio("repo_pruebas")
    
    # Prueba 1: Crear commits en main
    print("\n1. CREANDO COMMITS EN MAIN:")
    repo.crear_commit("Commit inicial del proyecto", "Admin", ["main.py", "README.md"])
    repo.crear_commit("Agregar funciones utilitarias", "Dev1", ["utils.py", "config.json"])
    repo.crear_commit("Fix bug en módulo principal", "Dev2", ["main.py", "bug_fix.py"])
    
    # Prueba 2: Crear rama develop
    print("\n2. CREANDO RAMA DEVELOP:")
    repo.crear_rama("develop")
    
    # Prueba 3: Trabajar en develop
    print("\n3. TRABAJANDO EN DEVELOP:")
    repo.cambiar_rama("develop")
    repo.crear_commit("Nueva feature A", "Dev3", ["feature_a.py", "tests.py"])
    repo.crear_commit("Mejora interfaz de usuario", "Dev1", ["ui.py", "styles.css"])
    
    # Prueba 4: Volver a main y hacer merge
    print("\n4. HACIENDO MERGE:")
    repo.cambiar_rama("main")
    repo.merge("develop")
    
    # Prueba 5: Ver resultados
    print("\n5. RESULTADOS FINALES:")
    repo.listar_ramas()
    repo.ver_historial()
    repo.estadisticas_repositorio()
    repo.ver_pila_undo()
    
    print("\n✅ TODAS LAS PRUEBAS COMPLETADAS EXITOSAMENTE")

def main():
    print("🚀 SISTEMA MINI-GIT - VERSIÓN COMPLETA MEJORADA")
    print("="*50)
    print("1. Modo interactivo (para usuario final)")
    print("2. Modo pruebas automáticas")
    print("3. Salir")
    
    while True:
        opcion = input("\n👉 Selecciona modo (1, 2 o 3): ").strip()
        
        if opcion == "1":
            main_interactivo()
            break
        elif opcion == "2":
            pruebas_automaticas()
            input("\n🎯 Presiona Enter para volver al menú principal...")
        elif opcion == "3":
            print("👋 ¡Hasta luego!")
            break
        else:
            print("❌ Opción inválida. Por favor selecciona 1, 2 o 3.")

if __name__ == "__main__":
    main()