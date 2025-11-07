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

  // Función para actualizar las listas de repositorios
  async function actualizarListaRepositorios() {
    try {
      const res = await fetch('/obtener_repositorios');
      const repositorios = await res.json();

      const selectRepo = document.getElementById('select-repositorio');
      if (selectRepo) {
        const repoActual = selectRepo.value;
        selectRepo.innerHTML = '<option value="">Selecciona repositorio</option>';

        repositorios.forEach(repo => {
          const option = document.createElement('option');
          option.value = repo;
          option.textContent = repo;
          if (repo === repoActual) option.selected = true;
          selectRepo.appendChild(option);
        });
      }
    } catch (error) {
      console.error('Error al actualizar lista de repositorios:', error);
    }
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
    if (!rama || !historialEl) {
      return;
    }

    try {
      const res = await fetch(`/historial?rama=${encodeURIComponent(rama)}`);
      const commits = await res.json();
      historialEl.innerHTML = "";

      // Agregar header con información de la rama
      const ramaHeader = document.createElement("div");
      ramaHeader.className = "rama-header p-3 bg-light border-bottom";
      ramaHeader.innerHTML = `
        <div class="d-flex align-items-center">
          <i class="fas fa-code-branch text-primary me-2"></i>
          <strong>Rama: ${rama}</strong>
          <span class="badge bg-secondary ms-2">${commits.length} commit${commits.length !== 1 ? 's' : ''}</span>
        </div>
      `;
      historialEl.appendChild(ramaHeader);

      if (commits.length === 0) {
        const emptyState = document.createElement("div");
        emptyState.className = "empty-state p-4 text-center";
        emptyState.innerHTML = `
          <i class="fas fa-code-branch fa-3x text-muted mb-3"></i>
          <h5>No hay commits en la rama "${rama}"</h5>
          <p class="text-muted">Crea tu primer commit para comenzar el historial de esta rama</p>
        `;
        historialEl.appendChild(emptyState);
        return;
      }

      commits.forEach((commit, index) => {
        const timelineItem = document.createElement("div");
        timelineItem.className = "timeline-item p-3 border-bottom";
        timelineItem.style.animationDelay = `${index * 0.1}s`;

        // Generar lista de archivos si existen
        let archivosHtml = '';
        if (commit.archivos && commit.archivos.length > 0) {
          archivosHtml = `
            <div class="commit-files mt-2">
              <small class="text-muted">
                <i class="fas fa-file me-1"></i>Archivos (${commit.archivos.length}):
              </small>
              <div class="ms-3">
                ${commit.archivos.map(archivo => `
                  <small class="d-block text-info">
                    <i class="fas fa-file-alt me-1"></i>${archivo}
                  </small>
                `).join('')}
              </div>
            </div>
          `;
        }

        timelineItem.innerHTML = `
          <div class="timeline-content">
            <div class="d-flex justify-content-between align-items-start mb-2">
              <span class="commit-hash badge bg-primary text-white" 
                    style="cursor: pointer;" 
                    title="Clic para usar en comparación"
                    data-hash="${commit.hash}">${commit.hash}</span>
              <small class="text-muted">
                <i class="fas fa-clock me-1"></i>${commit.fecha}
              </small>
            </div>
            <div class="commit-message fw-bold mb-2">${commit.mensaje}</div>
            <div class="commit-meta text-muted">
              <i class="fas fa-user me-1"></i>
              <strong>${commit.autor}</strong>
            </div>
            ${archivosHtml}
          </div>
        `;

        // Agregar evento click al hash para comparación
        const hashElement = timelineItem.querySelector('.commit-hash');
        hashElement.addEventListener('click', () => {
          const hash1Input = document.getElementById('hash1');
          const hash2Input = document.getElementById('hash2');

          if (!hash1Input.value) {
            hash1Input.value = commit.hash;
            mostrarToast(`Hash ${commit.hash} copiado al campo 1`, 'info');
          } else if (!hash2Input.value) {
            hash2Input.value = commit.hash;
            mostrarToast(`Hash ${commit.hash} copiado al campo 2`, 'info');
          } else {
            // Si ambos campos están llenos, reemplazar el primero
            hash1Input.value = commit.hash;
            hash2Input.value = '';
            mostrarToast(`Hash ${commit.hash} copiado al campo 1. Campo 2 limpiado.`, 'info');
          }
        });

        historialEl.appendChild(timelineItem);
      });
    } catch (error) {
      console.error('Error al cargar el historial:', error);
      historialEl.innerHTML = `
        <div class="empty-state p-4 text-center">
          <i class="fas fa-exclamation-triangle fa-3x text-warning mb-3"></i>
          <h5>Error al cargar el historial</h5>
          <p class="text-muted">Intenta recargar la página</p>
        </div>
      `;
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

      if (data.mensaje && data.mensaje.includes('No hay repositorio')) {
        mostrarToast(data.mensaje, 'warning');
      } else {
        mostrarToast(`Commit creado exitosamente: ${data.hash}`, 'success');
        // Recargar historial usando la rama actual
        const ramaActual = ramaActualEl ? ramaActualEl.textContent.trim() : 'main';
        if (ramaActual) {
          cargarHistorial(ramaActual);
        }
        formCommit.reset();
      }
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

        // Cambiar automáticamente a la nueva rama
        const cambiarRes = await fetch("/cambiar_rama", {
          method: "POST",
          body: new URLSearchParams({ nombre })
        });
        const cambiarData = await cambiarRes.json();

        if (cambiarData.mensaje.includes('Cambiado')) {
          ramaActualEl.textContent = nombre;
          cargarHistorial(nombre);
          mostrarToast(`Cambiado automáticamente a la rama '${nombre}'`, 'info');
        }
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

  // Crear nuevo repositorio
  const crearRepo = document.getElementById("crear-repositorio");
  if (crearRepo) {
    crearRepo.addEventListener("click", async () => {
      const nombre = document.getElementById("nuevo-repositorio").value.trim();
      if (!nombre) {
        mostrarToast('Por favor ingresa un nombre para el repositorio', 'warning');
        return;
      }

      const originalText = crearRepo.innerHTML;
      crearRepo.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
      crearRepo.disabled = true;

      try {
        const res = await fetch("/crear_repositorio", {
          method: "POST",
          body: new URLSearchParams({ nombre })
        });
        const data = await res.json();

        if (data.mensaje.includes('creado')) {
          mostrarToast(data.mensaje, 'success');
          await actualizarListaRepositorios();
          document.getElementById('nuevo-repositorio').value = '';
          // Recargar la página para mostrar el nuevo repositorio
          window.location.reload();
        } else {
          mostrarToast(data.mensaje, 'warning');
        }
      } catch (error) {
        mostrarToast('Error al crear el repositorio', 'error');
      } finally {
        crearRepo.innerHTML = originalText;
        crearRepo.disabled = false;
      }
    });
  }

  // Cambiar repositorio
  const cambiarRepo = document.getElementById("cambiar-repositorio");
  if (cambiarRepo) {
    cambiarRepo.addEventListener("click", async () => {
      const nombre = document.getElementById("select-repositorio").value;

      const originalText = cambiarRepo.innerHTML;
      cambiarRepo.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Cambiando...';
      cambiarRepo.disabled = true;

      try {
        const res = await fetch("/cambiar_repositorio", {
          method: "POST",
          body: new URLSearchParams({ nombre })
        });
        const data = await res.json();

        if (data.mensaje.includes('Cambiado')) {
          mostrarToast(data.mensaje, 'success');
          // Recargar la página para mostrar el nuevo repositorio
          window.location.reload();
        } else {
          mostrarToast(data.mensaje, 'error');
        }
      } catch (error) {
        mostrarToast('Error al cambiar de repositorio', 'error');
      } finally {
        cambiarRepo.innerHTML = originalText;
        cambiarRepo.disabled = false;
      }
    });
  }

  // Permitir crear repositorio con Enter
  const nuevoRepoInput = document.getElementById("nuevo-repositorio");
  if (nuevoRepoInput) {
    nuevoRepoInput.addEventListener("keypress", (e) => {
      if (e.key === 'Enter') {
        crearRepo.click();
      }
    });
  }

  // Comparar commits
  const compararBtn = document.getElementById("comparar-btn");
  if (compararBtn) {
    compararBtn.addEventListener("click", async () => {
      const hash1 = document.getElementById("hash1").value.trim();
      const hash2 = document.getElementById("hash2").value.trim();
      const resultadoDiv = document.getElementById("resultado-comparacion");

      if (!hash1 || !hash2) {
        mostrarToast('Por favor ingresa ambos hashes de commits', 'warning');
        return;
      }

      if (hash1 === hash2) {
        mostrarToast('No puedes comparar un commit consigo mismo', 'warning');
        return;
      }

      const originalText = compararBtn.innerHTML;
      compararBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Comparando...';
      compararBtn.disabled = true;

      try {
        const res = await fetch("/comparar_commits", {
          method: "POST",
          body: new URLSearchParams({ hash1, hash2 })
        });
        const data = await res.json();

        if (data.error) {
          mostrarToast(data.error, 'error');
          resultadoDiv.style.display = 'none';
        } else {
          // Mostrar resultado de la comparación
          resultadoDiv.style.display = 'block';

          if (data.hay_diferencias) {
            resultadoDiv.innerHTML = `
              <div class="alert alert-danger">
                <h6><i class="fas fa-exclamation-triangle me-2"></i>Hay diferencias entre los commits</h6>
                <p class="mb-2"><strong>Diferencias encontradas en:</strong></p>
                <ul class="mb-0">
                  ${data.diferencias.map(diff => `<li>${diff}</li>`).join('')}
                </ul>
              </div>
              <div class="row">
                <div class="col-md-6">
                  <div class="card">
                    <div class="card-header bg-primary text-white">
                      <small>Commit 1: ${data.commit1.hash}</small>
                    </div>
                    <div class="card-body">
                      <p><strong>Mensaje:</strong> ${data.commit1.mensaje}</p>
                      <p><strong>Autor:</strong> ${data.commit1.autor}</p>
                      <p><strong>Fecha:</strong> ${data.commit1.fecha}</p>
                      <p><strong>Archivos:</strong> ${data.commit1.archivos.length > 0 ? data.commit1.archivos.join(', ') : 'Ninguno'}</p>
                    </div>
                  </div>
                </div>
                <div class="col-md-6">
                  <div class="card">
                    <div class="card-header bg-secondary text-white">
                      <small>Commit 2: ${data.commit2.hash}</small>
                    </div>
                    <div class="card-body">
                      <p><strong>Mensaje:</strong> ${data.commit2.mensaje}</p>
                      <p><strong>Autor:</strong> ${data.commit2.autor}</p>
                      <p><strong>Fecha:</strong> ${data.commit2.fecha}</p>
                      <p><strong>Archivos:</strong> ${data.commit2.archivos.length > 0 ? data.commit2.archivos.join(', ') : 'Ninguno'}</p>
                    </div>
                  </div>
                </div>
              </div>
            `;
            mostrarToast('Se encontraron diferencias entre los commits', 'warning');
          } else {
            resultadoDiv.innerHTML = `
              <div class="alert alert-success">
                <h6><i class="fas fa-check-circle me-2"></i>No hay diferencias entre los commits</h6>
                <p class="mb-0">Los commits <code>${hash1}</code> y <code>${hash2}</code> son idénticos en mensaje, autor y archivos.</p>
              </div>
            `;
            mostrarToast('No se encontraron diferencias entre los commits', 'success');
          }
        }
      } catch (error) {
        mostrarToast('Error al comparar los commits', 'error');
        resultadoDiv.style.display = 'none';
      } finally {
        compararBtn.innerHTML = originalText;
        compararBtn.disabled = false;
      }
    });
  }

  // Inicializar historial y listas al cargar
  if (ramaActualEl && ramaActualEl.textContent && ramaActualEl.textContent.trim()) {
    cargarHistorial(ramaActualEl.textContent.trim());
  } else {
    // Mostrar mensaje cuando no hay repositorio
    if (historialEl) {
      historialEl.innerHTML = `
        <div class="empty-state p-4 text-center">
          <i class="fas fa-folder-open fa-3x text-muted mb-3"></i>
          <h5>No hay repositorio seleccionado</h5>
          <p class="text-muted">Crea o selecciona un repositorio para comenzar</p>
        </div>
      `;
    }
  }
  actualizarListasRamas();
  actualizarListaRepositorios();

  // Mostrar mensaje de bienvenida
  setTimeout(() => {
    mostrarToast('¡Bienvenido a Mini Git! Sistema de control de versiones.', 'success');
  }, 1000);
});
