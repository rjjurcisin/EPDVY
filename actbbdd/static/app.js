/* ActBBDD — Lógica del cliente (JavaScript vanilla, sin frameworks) */
(function () {
    "use strict";

    const $ = (id) => document.getElementById(id);

    const estado = {
        archivo: null
    };

    const $textoEstado = $("texto-estado");
    const $mensajeCarga = $("mensaje-carga");
    const $mensajeActualizar = $("mensaje-actualizar");

    /* ---------- Utilidades ---------- */
    function mostrarMensaje(el, texto, tipo) {
        el.textContent = texto;
        el.className = "mensaje" + (tipo ? " " + tipo : "");
    }

    function rellenarTabla(idTabla, datos) {
        const tbody = document.querySelector("#" + idTabla + " tbody");
        tbody.innerHTML = "";
        if (!datos || Object.keys(datos).length === 0) {
            const fila = document.createElement("tr");
            const celda = document.createElement("td");
            celda.colSpan = 2;
            celda.textContent = "Sin datos";
            fila.appendChild(celda);
            tbody.appendChild(fila);
            return;
        }
        for (const [clave, valor] of Object.entries(datos)) {
            const fila = document.createElement("tr");
            const td1 = document.createElement("td");
            td1.textContent = clave;
            const td2 = document.createElement("td");
            td2.textContent = valor;
            fila.appendChild(td1);
            fila.appendChild(td2);
            tbody.appendChild(fila);
        }
    }

    /* ---------- Estado de la BBDD ---------- */
    async function consultarEstado() {
        try {
            const resp = await fetch("/api/estado");
            const datos = await resp.json();
            if (datos.ok) {
                $textoEstado.textContent =
                    "MongoDB conectado (" + datos.mongo_uri + " / " + datos.db_name +
                    ") · vídeos en la colección «videos»: " + datos.videos_en_bbdd + ".";
            } else {
                $textoEstado.textContent = "⚠️ No se pudo conectar con MongoDB: " + (datos.error || "error desconocido");
            }
        } catch (e) {
            $textoEstado.textContent = "⚠️ Error consultando el estado de la BBDD: " + e.message;
        }
    }

    /* ---------- Carga del Excel ---------- */
    async function cargarExcel() {
        const input = $("input-archivo");
        const archivo = input.files && input.files[0];
        if (!archivo) {
            mostrarMensaje($mensajeCarga, "Selecciona primero un archivo .xlsx.", "error");
            return;
        }

        const btn = $("btn-cargar");
        btn.disabled = true;
        mostrarMensaje($mensajeCarga, "Analizando el fichero…", "");

        const formData = new FormData();
        formData.append("archivo", archivo);

        try {
            const resp = await fetch("/api/cargar", { method: "POST", body: formData });
            const datos = await resp.json();
            if (!resp.ok || !datos.ok) {
                mostrarMensaje($mensajeCarga, datos.error || "Error al cargar el fichero.", "error");
                return;
            }

            estado.archivo = datos.archivo;
            mostrarMensaje($mensajeCarga, "Fichero «" + datos.archivo + "» cargado correctamente.", "ok");

            // Estadísticas
            const s = datos.stats;
            $("stat-registros").textContent = s.total_registros;
            $("stat-canales").textContent = s.canales_diferentes;
            $("stat-prompts").textContent = s.tipos["Raw Prompt"] || 0;
            $("stat-urls").textContent = s.tipos["URL"] || 0;
            rellenarTabla("tabla-tipos", s.tipos);
            rellenarTabla("tabla-prompts-cat", s.prompts_por_categoria);
            rellenarTabla("tabla-categorias", s.categorias);

            $("seccion-stats").classList.remove("oculto");
            // Habilitar el botón de actualización tras cargar y analizar el fichero
            $("btn-actualizar").disabled = false;
            $("panel-resultado").classList.add("oculto");
            $("mensaje-actualizar").textContent = "";
        } catch (e) {
            mostrarMensaje($mensajeCarga, "Error de red: " + e.message, "error");
        } finally {
            btn.disabled = false;
        }
    }

    /* ---------- Actualización de la BBDD ---------- */
    async function actualizarBBDD() {
        if (!estado.archivo) {
            mostrarMensaje($mensajeActualizar, "Primero carga un fichero Excel.", "error");
            return;
        }

        const btn = $("btn-actualizar");
        btn.disabled = true;
        mostrarMensaje($mensajeActualizar, "Sincronizando con MongoDB…", "");

        try {
            const resp = await fetch("/api/actualizar", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ archivo: estado.archivo })
            });
            const datos = await resp.json();
            if (!resp.ok || !datos.ok) {
                mostrarMensaje($mensajeActualizar, datos.error || "Error al sincronizar.", "error");
                return;
            }

            const r = datos.resultado;
            const lista = $("lista-resultado");
            lista.innerHTML = "";
            const filas = [
                ["Vídeos en la BBDD antes", r.videos_en_bbdd_antes],
                ["Insertados (videoId nuevos)", r.insertados],
                ["Actualizados (existían)", r.actualizados],
                ["Sin cambios", r.sin_cambios],
                ["Filas sin videoId (omitidas)", r.filas_sin_video_id],
                ["Vídeos en la BBDD después", r.videos_en_bbdd_despues]
            ];
            for (const [etiqueta, valor] of filas) {
                const li = document.createElement("li");
                li.innerHTML = etiqueta + ": <span class='num'>" + valor + "</span>";
                lista.appendChild(li);
            }
            if (r.errores && r.errores.length > 0) {
                const li = document.createElement("li");
                li.style.color = "var(--peligro)";
                li.textContent = "Errores: " + r.errores.join(" · ");
                lista.appendChild(li);
            }

            $("panel-resultado").classList.remove("oculto");
            mostrarMensaje($mensajeActualizar, "Sincronización finalizada.", "ok");
            consultarEstado(); // refrescar contador de la BBDD
        } catch (e) {
            mostrarMensaje($mensajeActualizar, "Error de red: " + e.message, "error");
        } finally {
            btn.disabled = false;
        }
    }

    /* ---------- Eventos ---------- */
    $("btn-cargar").addEventListener("click", cargarExcel);
    $("btn-actualizar").addEventListener("click", actualizarBBDD);

    // Permitir Enter en el campo de archivo
    $("input-archivo").addEventListener("keydown", (e) => {
        if (e.key === "Enter") cargarExcel();
    });

    consultarEstado();
})();
