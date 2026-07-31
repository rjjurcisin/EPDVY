document.addEventListener("DOMContentLoaded", () => {
    // DOM Elements
    const channelsInput = document.getElementById("channels-input");
    const maxVideosInput = document.getElementById("max-videos");
    const useWhisperInput = document.getElementById("use-whisper");
    const videoCountLabel = document.getElementById("video-count-label");
    const btnStart = document.getElementById("btn-start");
    const btnClear = document.getElementById("btn-clear");
    const btnClearLogs = document.getElementById("btn-clear-logs");
    
    const progressBar = document.getElementById("progress-bar");
    const progressText = document.getElementById("progress-text");
    const progressCounter = document.getElementById("progress-counter");
    const statusTag = document.getElementById("status-tag");
    const logConsole = document.getElementById("log-console");

    const kpiChannels = document.getElementById("kpi-channels");
    const kpiDocs = document.getElementById("kpi-docs");
    const kpiPrompts = document.getElementById("kpi-prompts");
    const kpiTotal = document.getElementById("kpi-total");

    const searchInput = document.getElementById("search-input");
    const filterCategory = document.getElementById("filter-category");
    const filterSource = document.getElementById("filter-source");
    const resultsTbody = document.getElementById("results-tbody");
    const resultsCountBadge = document.getElementById("results-count-badge");

    const btnExportCsv = document.getElementById("btn-export-csv");
    const btnExportXlsx = document.getElementById("btn-export-xlsx");

    // Modal Elements
    const modal = document.getElementById("detail-modal");
    const modalClose = document.getElementById("modal-close");
    const btnCloseModal = document.getElementById("btn-close-modal");
    const btnCopyModal = document.getElementById("btn-copy-modal");
    const modalChannel = document.getElementById("modal-channel");
    const modalVideoLink = document.getElementById("modal-video-link");
    const modalSource = document.getElementById("modal-source");
    const modalCategory = document.getElementById("modal-category");
    const modalContentArea = document.getElementById("modal-content-area");
    const modalDescriptionArea = document.getElementById("modal-description-area");
    const modalPinnedArea = document.getElementById("modal-pinned-area");
    const modalSnippetArea = document.getElementById("modal-snippet-area");

    // State Variables
    let currentTaskId = null;
    let extractedData = [];
    let eventSource = null;

    // Slider label sync
    maxVideosInput.addEventListener("input", (e) => {
        videoCountLabel.textContent = e.target.value;
    });

    // Clear Form
    btnClear.addEventListener("click", () => {
        channelsInput.value = "";
        maxVideosInput.value = 20;
        videoCountLabel.textContent = "20";
        if (useWhisperInput) useWhisperInput.checked = false;
    });

    // Clear Logs
    btnClearLogs.addEventListener("click", () => {
        logConsole.innerHTML = '<div class="log-line text-muted">> Consola limpiada.</div>';
    });

    function addLog(message, isError = false) {
        const line = document.createElement("div");
        line.className = isError ? "log-line text-rose" : "log-line";
        line.textContent = `> ${message}`;
        logConsole.appendChild(line);
        logConsole.scrollTop = logConsole.scrollHeight;
    }

    function setStatus(status, text) {
        statusTag.className = `status-tag tag-${status}`;
        statusTag.textContent = text;
    }

    function connectEventSource(taskId) {
        if (eventSource) eventSource.close();
        eventSource = new EventSource(`/api/stream/${taskId}`);

        eventSource.onmessage = (event) => {
            const msg = JSON.parse(event.data);
            if (msg.type === "log") {
                addLog(msg.message);
            } else if (msg.type === "progress") {
                progressBar.style.width = `${msg.progress}%`;
                progressText.textContent = `${msg.progress}% completado`;
            } else if (msg.type === "completed") {
                setStatus("done", "Completado");
                progressBar.style.width = "100%";
                progressText.textContent = "100% completado";
                btnStart.disabled = false;
                eventSource.close();
                localStorage.removeItem("active_task_id");
                fetchTaskResults(taskId);
            } else if (msg.type === "done") {
                // El stream terminó: si la tarea completó, cargar los resultados
                if (msg.status === "completed") fetchTaskResults(taskId);
            } else if (msg.type === "error") {
                setStatus("idle", "Error");
                addLog(msg.message, true);
                btnStart.disabled = false;
                eventSource.close();
                localStorage.removeItem("active_task_id");
            }
        };

        eventSource.onerror = () => {
            eventSource.close();
        };
    }

    // Start Analysis
    btnStart.addEventListener("click", async () => {
        const rawText = channelsInput.value.trim();
        if (!rawText) {
            alert("Por favor ingresa al menos un canal de YouTube.");
            return;
        }

        const maxVideos = parseInt(maxVideosInput.value, 10) || 20;
        const useWhisper = useWhisperInput ? useWhisperInput.checked : false;

        // Reset UI
        extractedData = [];
        renderResultsTable([]);
        updateKPIs(0, 0, 0, 0);
        btnExportCsv.disabled = true;
        btnExportXlsx.disabled = true;
        btnStart.disabled = true;

        setStatus("running", "Analizando");
        progressBar.style.width = "0%";
        progressText.textContent = "0% completado";
        addLog("Iniciando solicitud de análisis al servidor...");

        try {
            const res = await fetch("/api/analyze", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    channels: rawText,
                    max_videos: maxVideos,
                    use_whisper: useWhisper
                })
            });

            const data = await res.json();
            if (!res.ok) {
                throw new Error(data.error || "Error al iniciar el análisis");
            }

            currentTaskId = data.task_id;
            localStorage.setItem("active_task_id", currentTaskId);
            addLog(`Tarea iniciada con ID: ${currentTaskId}`);

            // Connect SSE Stream
            connectEventSource(currentTaskId);

        } catch (err) {
            setStatus("idle", "Error");
            addLog(err.message, true);
            btnStart.disabled = false;
        }
    });

    // Fetch Completed Task Results
    async function fetchTaskResults(taskId) {
        try {
            const res = await fetch(`/api/results/${taskId}`);
            const data = await res.json();

            if (res.ok && data.results) {
                extractedData = data.results;
                renderResultsTable(extractedData);

                // Calculate KPIs
                const uniqueChannels = data.videos && data.videos.length > 0
                    ? new Set(data.videos.map(v => v.Canal)).size
                    : (data.processed_channels || 0);
                const docsCount = extractedData.filter(d => d.type === "URL").length;
                const promptsCount = extractedData.filter(d => d.type === "Raw Prompt").length;

                updateKPIs(uniqueChannels, docsCount, promptsCount, extractedData.length);

                const hasData = extractedData.length > 0 || (data.videos && data.videos.length > 0);
                btnExportCsv.disabled = !hasData;
                btnExportXlsx.disabled = !hasData;
            }
        } catch (err) {
            addLog(`Error al obtener resultados: ${err.message}`, true);
        }
    }

    function updateKPIs(channels, docs, prompts, total) {
        kpiChannels.textContent = channels;
        kpiDocs.textContent = docs;
        kpiPrompts.textContent = prompts;
        kpiTotal.textContent = total;
    }

    // Category Tag Styling
    function getCategoryBadge(cat) {
        let cls = "cat-other";
        if (cat.includes("Google Doc")) cls = "cat-gdoc";
        else if (cat.includes("Drive")) cls = "cat-gdrive";
        else if (cat.includes("Notion")) cls = "cat-notion";
        else if (cat.includes("GitHub")) cls = "cat-github";
        else if (cat.includes("ChatGPT")) cls = "cat-chatgpt";
        else if (cat.includes("Prompt")) cls = "cat-prompt";

        return `<span class="tag-cat ${cls}">${cat}</span>`;
    }

    // Render Table
    function renderResultsTable(items) {
        resultsCountBadge.textContent = `${items.length} elementos`;

        if (!items || items.length === 0) {
            resultsTbody.innerHTML = `
                <tr class="empty-row">
                    <td colspan="9">
                        <div class="empty-state">
                            <i class="fa-solid fa-folder-open"></i>
                            <p>No se encontraron datos extraídos.</p>
                        </div>
                    </td>
                </tr>`;
            return;
        }

        resultsTbody.innerHTML = items.map((item, idx) => `
            <tr>
                <td><strong>${escapeHtml(item.channel_name)}</strong></td>
                <td>
                    <a href="${escapeHtml(item.video_url)}" target="_blank" class="meta-link">
                        ${escapeHtml(item.video_title)}
                    </a>
                </td>
                <td><span class="badge badge-purple">${escapeHtml(item.source)}</span></td>
                <td>${getCategoryBadge(item.category)}</td>
                <td>${item.type === 'URL' ? '<i class="fa-solid fa-link"></i> URL' : '<i class="fa-solid fa-align-left"></i> Prompt'}</td>
                <td style="max-width: 250px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">
                    ${item.type === 'URL' ? `<a href="${escapeHtml(item.content)}" target="_blank" class="meta-link">${escapeHtml(item.content)}</a>` : escapeHtml(item.snippet)}
                </td>
                <td style="max-width: 200px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="${escapeHtml((item.description || '').substring(0, 300))}">
                    ${escapeHtml((item.description || '').substring(0, 80))}${(item.description || '').length > 80 ? '...' : ''}
                </td>
                <td style="max-width: 200px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="${escapeHtml((item.pinned_comment || '').substring(0, 300))}">
                    ${item.pinned_comment ? escapeHtml((item.pinned_comment || '').substring(0, 80)) + ((item.pinned_comment || '').length > 80 ? '...' : '') : '<span class="text-muted">—</span>'}
                </td>
                <td>
                    <button class="btn btn-secondary btn-sm btn-inspect" data-idx="${idx}">
                        <i class="fa-solid fa-eye"></i> Detalle
                    </button>
                </td>
            </tr>
        `).join("");

        // Attach Inspect Modal Listeners
        document.querySelectorAll(".btn-inspect").forEach(btn => {
            btn.addEventListener("click", (e) => {
                const idx = parseInt(e.currentTarget.getAttribute("data-idx"), 10);
                openModal(items[idx]);
            });
        });
    }

    // Search and Filter Listeners
    function applyFilters() {
        const query = searchInput.value.toLowerCase().trim();
        const categoryFilter = filterCategory.value;
        const sourceFilter = filterSource.value;

        const filtered = extractedData.filter(item => {
            const matchesQuery = !query || 
                item.channel_name.toLowerCase().includes(query) ||
                item.video_title.toLowerCase().includes(query) ||
                item.content.toLowerCase().includes(query) ||
                item.snippet.toLowerCase().includes(query) ||
                (item.description || '').toLowerCase().includes(query) ||
                (item.pinned_comment || '').toLowerCase().includes(query);

            const matchesCategory = !categoryFilter || item.category === categoryFilter;
            const matchesSource = !sourceFilter || item.source === sourceFilter;

            return matchesQuery && matchesCategory && matchesSource;
        });

        renderResultsTable(filtered);
    }

    searchInput.addEventListener("input", applyFilters);
    filterCategory.addEventListener("change", applyFilters);
    filterSource.addEventListener("change", applyFilters);

    // Modal Control
    function openModal(item) {
        modalChannel.textContent = item.channel_name;
        modalVideoLink.textContent = item.video_title;
        modalVideoLink.href = item.video_url;
        modalSource.textContent = item.source;
        modalCategory.textContent = item.category;
        modalContentArea.value = item.content;
        modalDescriptionArea.value = item.description || '(Sin descripción disponible)';
        modalPinnedArea.value = item.pinned_comment || '(Sin comentario fijado)';
        modalSnippetArea.textContent = item.snippet;

        modal.classList.add("active");
    }

    function closeModal() {
        modal.classList.remove("active");
    }

    modalClose.addEventListener("click", closeModal);
    btnCloseModal.addEventListener("click", closeModal);

    btnCopyModal.addEventListener("click", () => {
        modalContentArea.select();
        navigator.clipboard.writeText(modalContentArea.value);
        alert("¡Contenido copiado al portapapeles!");
    });

    // Export Actions
    btnExportCsv.addEventListener("click", () => {
        if (!currentTaskId) return;
        window.location.href = `/api/export/csv/${currentTaskId}`;
    });

    btnExportXlsx.addEventListener("click", () => {
        if (!currentTaskId) return;
        window.location.href = `/api/export/xlsx/${currentTaskId}`;
    });

    function escapeHtml(str) {
        return (str || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
    }

    // Auto-reconnect to active task if browser is refreshed or reopened
    const savedTaskId = localStorage.getItem("active_task_id");
    if (savedTaskId) {
        currentTaskId = savedTaskId;
        addLog(`Reconectando a la tarea en curso (ID: ${currentTaskId})...`);
        
        fetch(`/api/results/${currentTaskId}`)
            .then(res => {
                if (!res.ok) {
                    throw new Error("Tarea no encontrada en el servidor.");
                }
                return res.json();
            })
            .then(data => {
                if (data.status === "completed") {
                    // Ya está completado. Mostrar resultados inmediatamente.
                    setStatus("done", "Completado");
                    progressBar.style.width = "100%";
                    progressText.textContent = "100% completado";
                    btnStart.disabled = false;
                    localStorage.removeItem("active_task_id");
                    
                    // Restaurar logs
                    if (data.logs && data.logs.length > 0) {
                        logConsole.innerHTML = "";
                        data.logs.forEach(log => addLog(log));
                    }
                    
                    extractedData = data.results || [];
                    renderResultsTable(extractedData);
                    
                    const uniqueChannels = data.videos && data.videos.length > 0
                        ? new Set(data.videos.map(v => v.Canal)).size
                        : (data.processed_channels || 0);
                    const docsCount = extractedData.filter(d => d.type === "URL").length;
                    const promptsCount = extractedData.filter(d => d.type === "Raw Prompt").length;
                    updateKPIs(uniqueChannels, docsCount, promptsCount, extractedData.length);
                    
                    const hasData = extractedData.length > 0 || (data.videos && data.videos.length > 0);
                    btnExportCsv.disabled = !hasData;
                    btnExportXlsx.disabled = !hasData;
                    addLog("Resultados cargados desde el servidor.");
                    
                } else if (data.status === "failed") {
                    // Ya falló. Mostrar error.
                    setStatus("idle", "Error");
                    btnStart.disabled = false;
                    localStorage.removeItem("active_task_id");
                    if (data.logs && data.logs.length > 0) {
                        logConsole.innerHTML = "";
                        data.logs.forEach(log => addLog(log));
                    }
                    addLog(data.error || "La tarea terminó con error.", true);
                    
                } else {
                    // Sigue ejecutándose en segundo plano. Restaurar logs y conectar SSE.
                    setStatus("running", "Analizando");
                    btnStart.disabled = true;
                    progressBar.style.width = `${data.progress || 0}%`;
                    progressText.textContent = `${data.progress || 0}% completado`;
                    
                    if (data.logs && data.logs.length > 0) {
                        logConsole.innerHTML = "";
                        data.logs.forEach(log => addLog(log));
                    }
                    
                    connectEventSource(currentTaskId);
                }
            })
            .catch(err => {
                console.error("Error al reconectar:", err);
                localStorage.removeItem("active_task_id");
                setStatus("idle", "En Espera");
                btnStart.disabled = false;
            });
    }
});
