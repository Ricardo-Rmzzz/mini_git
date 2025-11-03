document.addEventListener("DOMContentLoaded", () => {
  const formCommit = document.getElementById("form-commit");
  const crearRama = document.getElementById("crear-rama");
  const cambiarRama = document.getElementById("cambiar-rama");
  const mergeBtn = document.getElementById("merge-btn");
  const historialEl = document.getElementById("historial");
  const ramaActualEl = document.getElementById("rama-actual");
  const toastEl = document.getElementById("toast");
  const toastMessage = document.getElementById("toast-message");
  const toast = new bootstrap.Toast(toastEl);

  // Función para mostrar notificaciones
  function mostrarToast(mensaje, tipo = 'info') {
    const iconos = {
      success: 'fas fa-check-circle text-success',
      error: 'fas fa-exclamation-circle text-danger',
      warning: 'fas fa-exclamation-triangle text-warning',
      info: 'fas fa-info-circle text-primary'
    };
    
    const toastHeader = toastEl.querySelector('.toast-header i');
    toastHeader.className = iconos[tipo] + ' me-2';
    toastMessage.textContent = mensaje;
    toast.show();
  }

  // Función para actualizar las listas de ramas
  async function actualizarListasRamas() {
    try {
      const res = await fetch('/obtener_ramas');
      const ramas = await res.json();
      
      // Actualizar select de cambiar rama
      const selectRama = document.getElementById('select-rama');
      const ramaActual = selectRama.value;
      selectRama.innerHTML = '';
      
      // Actualizar selects de merge
      const selectOrigen = document.getElementById('origen');
      const selectDestino = document.getElementById('destino');
      const origenActual = selectOrigen.value;
      const destinoActual = selectDestino.value;
      
      selectOrigen.innerHTML = '<option value="">Selecciona rama origen</option>';
      selectDestino.innerHTML = '<option value="">Selecciona rama destino</option>';
      
      ramas.forEach(rama => {
        // Select de cambiar rama
        const option1 = document.createElement('option');
        option1.value = rama;
        option1.textContent = rama;
        if (rama === ramaActual) option1.selected = true;
        selectRama.appendChild(option1);
        
        // Select origen merge
        const option2 = document.createElement('option');
        option2.value = rama;
        option2.textContent = rama;
        if (rama === origenActual) option2.selected = true;
        selectOrigen.appendChild(option2);
        
        // Select destino merge
        const option3 = document.createElement('option');
        option3.value = rama;
        option3.textContent = rama;
        if (rama === destinoActual) option3.selected = true;
        selectDestino.appendChild(option3);
      });
    } catch (error) {
      console.error('Error al actualizar listas de ramas:', error);
    }
  }

  // Función para cargar historial con nueva interfaz
  async function cargarHistorial(rama) {
    try {
      const res = await fetch(`/historial?rama=${rama}`);
      const commits = await res.json();
      historialEl.innerHTML = "";
      
      if (commits.length === 0) {
        historialEl.innerHTML = `
          <div class="empty-state">
            <i class="fas fa-code-branch"></i>
            <h5>No hay commits en esta rama</h5>
            <p class="text-muted">Crea tu primer commit para comenzar</p>
          </div>
        `;
        return;
      }

      commits.forEach((commit, index) => {
        const timelineItem = document.createElement("div");
        timelineItem.className = "timeline-item";
        timelineItem.style.animationDelay = `${index * 0.1}s`;
        
        timelineItem.innerHTML = `
          <div class="timeline-content">
            <div class="d-flex justify-content-between align-items-start mb-2">
              <span class="commit-hash">${commit.hash}</span>
              <small class="text-muted">
                <i class="fas fa-clock me-1"></i>${commit.fecha}
              </small>
            </div>
            <div class="commit-message">${commit.mensaje}</div>
            <div class="commit-meta">
              <i class="fas fa-user me-1"></i>
              <strong>${commit.autor}</strong>
            </div>
          </div>
        `;
        
        historialEl.appendChild(timelineItem);
      });
    } catch (error) {
      mostrarToast('Error al cargar el historial', 'error');
    }
  }

  // Manejar envío de commits
  formCommit.addEventListener("submit", async (e) => {
    e.preventDefault();
    
    const submitBtn = formCommit.querySelector('button[type="submit"]');
    const originalText = submitBtn.innerHTML;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Creando...';
    submitBtn.disabled = true;

    try {
      const formData = new FormData(formCommit);
      const res = await fetch("/commit", { method: "POST", body: formData });
      const data = await res.json();
      
      mostrarToast(`Commit creado exitosamente: ${data.hash}`, 'success');
      cargarHistorial(ramaActualEl.textContent);
      formCommit.reset();
    } catch (error) {
      mostrarToast('Error al crear el commit', 'error');
    } finally {
      submitBtn.innerHTML = originalText;
      submitBtn.disabled = false;
    }
  });

  // Crear nueva rama
  crearRama.addEventListener("click", async () => {
    const nombre = document.getElementById("nueva-rama").value.trim();
    if (!nombre) {
      mostrarToast('Por favor ingresa un nombre para la rama', 'warning');
      return;
    }

    const originalText = crearRama.innerHTML;
    crearRama.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
    crearRama.disabled = true;

    try {
      const res = await fetch("/crear_rama", {
        method: "POST",
        body: new URLSearchParams({ nombre })
      });
      const data = await res.json();
      
      if (data.mensaje.includes('creada')) {
        mostrarToast(data.mensaje, 'success');
        // Actualizar todas las listas de ramas
        await actualizarListasRamas();
        document.getElementById('nueva-rama').value = '';
      } else {
        mostrarToast(data.mensaje, 'warning');
      }
    } catch (error) {
      mostrarToast('Error al crear la rama', 'error');
    } finally {
      crearRama.innerHTML = originalText;
      crearRama.disabled = false;
    }
  });

  // Cambiar rama
  cambiarRama.addEventListener("click", async () => {
    const nombre = document.getElementById("select-rama").value;
    
    const originalText = cambiarRama.innerHTML;
    cambiarRama.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Cambiando...';
    cambiarRama.disabled = true;

    try {
      const res = await fetch("/cambiar_rama", {
        method: "POST",
        body: new URLSearchParams({ nombre })
      });
      const data = await res.json();
      
      if (data.mensaje.includes('Cambiado')) {
        mostrarToast(data.mensaje, 'success');
        ramaActualEl.textContent = nombre;
        cargarHistorial(nombre);
      } else {
        mostrarToast(data.mensaje, 'error');
      }
    } catch (error) {
      mostrarToast('Error al cambiar de rama', 'error');
    } finally {
      cambiarRama.innerHTML = originalText;
      cambiarRama.disabled = false;
    }
  });

  // Hacer merge
  mergeBtn.addEventListener("click", async () => {
    const origen = document.getElementById("origen").value;
    const destino = document.getElementById("destino").value;
    
    if (!origen || !destino) {
      mostrarToast('Por favor selecciona ambas ramas para el merge', 'warning');
      return;
    }

    if (origen === destino) {
      mostrarToast('No puedes fusionar una rama consigo misma', 'warning');
      return;
    }

    const originalText = mergeBtn.innerHTML;
    mergeBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Fusionando...';
    mergeBtn.disabled = true;

    try {
      const res = await fetch("/merge", {
        method: "POST",
        body: new URLSearchParams({ origen, destino })
      });
      const data = await res.json();
      
      if (data.mensaje.includes('completado')) {
        mostrarToast(data.mensaje, 'success');
        cargarHistorial(destino);
        document.getElementById("origen").value = '';
        document.getElementById("destino").value = '';
      } else {
        mostrarToast(data.mensaje, 'warning');
      }
    } catch (error) {
      mostrarToast('Error al realizar el merge', 'error');
    } finally {
      mergeBtn.innerHTML = originalText;
      mergeBtn.disabled = false;
    }
  });

  // Permitir crear rama con Enter
  document.getElementById("nueva-rama").addEventListener("keypress", (e) => {
    if (e.key === 'Enter') {
      crearRama.click();
    }
  });

  // Inicializar historial y listas al cargar
  cargarHistorial(ramaActualEl.textContent);
  actualizarListasRamas();
  
  // Mostrar mensaje de bienvenida
  setTimeout(() => {
    mostrarToast('¡Bienvenido a Mini Git! Sistema de control de versiones listo.', 'success');
  }, 1000);
});
