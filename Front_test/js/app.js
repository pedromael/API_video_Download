(function () {
    "use strict";

    const api = new DownloaderAPI(API_BASE_URL);

    const elements = {
        form: document.getElementById("search-form"),
        urlInput: document.getElementById("url-input"),
        searchBtn: document.getElementById("search-btn"),
        pasteBtn: document.getElementById("paste-btn"),
        clearBtn: document.getElementById("clear-btn"),
        themeToggle: document.getElementById("theme-toggle"),
        videoInfo: document.getElementById("video-info"),
        downloadSection: document.getElementById("download-section"),
        downloadUrlDisplay: document.getElementById("download-url-display"),
        downloadBtn: document.getElementById("download-btn"),
        copyLinkBtn: document.getElementById("copy-link-btn"),
        shareBtn: document.getElementById("share-btn"),
        historyList: document.getElementById("history-list"),
        clearHistoryBtn: document.getElementById("clear-history-btn"),
        progressBar: document.getElementById("progress-bar"),
        progressFill: document.getElementById("progress-fill"),
    };

    let currentVideoUrl = "";
    let currentVideoTitle = "";
    let currentThumbnail = "";
    let currentDownloadUrl = "";
    let currentFormatId = "";

    const THEME_KEY = "vd-theme";

    function initTheme() {
        const saved = localStorage.getItem(THEME_KEY) || "light";
        document.documentElement.setAttribute("data-theme", saved);
        const icon = elements.themeToggle.querySelector("i");
        icon.className = saved === "dark" ? "bi bi-sun-fill" : "bi bi-moon-fill";
    }

    function toggleTheme() {
        const current = document.documentElement.getAttribute("data-theme");
        const next = current === "dark" ? "light" : "dark";
        document.documentElement.setAttribute("data-theme", next);
        localStorage.setItem(THEME_KEY, next);
        const icon = elements.themeToggle.querySelector("i");
        icon.className = next === "dark" ? "bi bi-sun-fill" : "bi bi-moon-fill";
    }

    function setLoading(loading) {
        elements.searchBtn.disabled = loading;
        elements.pasteBtn.disabled = loading;
        elements.clearBtn.disabled = loading;
        if (loading) {
            elements.searchBtn.innerHTML =
                '<span class="spinner"></span> Buscando...';
            elements.progressBar.classList.add("active");
            simulateProgress();
        } else {
            elements.searchBtn.innerHTML =
                '<i class="bi bi-search"></i> Buscar vídeo';
            elements.progressBar.classList.remove("active");
            elements.progressFill.style.width = "0%";
        }
    }

    let progressInterval = null;

    function simulateProgress() {
        let p = 0;
        clearInterval(progressInterval);
        progressInterval = setInterval(() => {
            if (p >= 85) {
                clearInterval(progressInterval);
                return;
            }
            p += Math.random() * 8;
            if (p > 85) p = 85;
            elements.progressFill.style.width = p + "%";
        }, 400);
    }

    function completeProgress() {
        clearInterval(progressInterval);
        elements.progressFill.style.width = "100%";
        setTimeout(() => {
            elements.progressBar.classList.remove("active");
            elements.progressFill.style.width = "0%";
        }, 400);
    }

    async function handleSearch(e) {
        e.preventDefault();
        const url = elements.urlInput.value.trim();
        if (!url) {
            showToast("Por favor, insira uma URL.", "warning");
            return;
        }

        currentVideoUrl = url;
        elements.downloadSection.classList.remove("visible");
        elements.downloadSection.style.display = "none";
        setLoading(true);
        showSkeleton();

        try {
            const data = await api.getVideoInfo(url);
            showVideoInfo(data);

            const formatsContainer = document.createElement("div");
            formatsContainer.className = "formats-section";
            formatsContainer.id = "formats-section";
            formatsContainer.innerHTML = buildFormatsTable(data);
            elements.videoInfo.appendChild(formatsContainer);

            completeProgress();
            showToast("Informações carregadas!", "success");
        } catch (err) {
            hideSkeleton();
            completeProgress();
            showError(err.message);
            showToast(err.message, "error");
        } finally {
            setLoading(false);
        }
    }

    function showVideoInfo(data) {
        hideSkeleton();
        currentVideoTitle = data.title || "";
        currentThumbnail = data.thumbnail || "";

        const views = data.view_count
            ? Number(data.view_count).toLocaleString("pt-BR")
            : null;
        const uploadDate = data.upload_date
            ? `${data.upload_date.slice(0, 4)}-${data.upload_date.slice(
                  4,
                  6
              )}-${data.upload_date.slice(6, 8)}`
            : null;

        const platform = getPlatform(currentVideoUrl);

        const html = `
            <div class="video-card glass" style="border-radius: var(--radius);">
                <div class="video-thumbnail">
                    <img
                        src="${data.thumbnail || "assets/placeholder.jpg"}"
                        alt="${escapeHtml(data.title || "Thumbnail")}"
                        loading="lazy"
                        onerror="this.src='data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%22280%22 height=%22158%22 fill=%22%234a4a6a%22%3E%3Crect width=%22280%22 height=%22158%22/%3E%3Ctext x=%22140%22 y=%2280%22 text-anchor=%22middle%22 fill=%22%23888%22 font-size=%2214%22%3ESem imagem%3C/text%3E%3C/svg%3E'"
                    />
                    <span class="duration-badge">
                        <i class="bi bi-play-fill"></i>
                        ${formatDuration(data.duration)}
                    </span>
                </div>
                <div class="video-details">
                    <h2>${escapeHtml(data.title || "Sem título")}</h2>
                    <div class="channel">
                        <i class="bi bi-person-video3"></i>
                        ${escapeHtml(data.uploader || "Desconhecido")}
                    </div>
                    <div class="video-meta">
                        <span class="meta-item">
                            <i class="bi bi-clock"></i>
                            ${formatDuration(data.duration)}
                        </span>
                        <span class="meta-item">
                            <i class="bi bi-globe2"></i>
                            ${platform}
                        </span>
                        ${
                            uploadDate
                                ? `<span class="meta-item"><i class="bi bi-calendar3"></i>${uploadDate}</span>`
                                : ""
                        }
                        ${
                            views
                                ? `<span class="meta-item"><i class="bi bi-eye"></i>${views} visualizações</span>`
                                : ""
                        }
                    </div>
                    <div class="video-actions">
                        <button class="btn btn-sm btn-outline" onclick="openInNewTab('${escapeHtml(
                            currentVideoUrl
                        )}')">
                            <i class="bi bi-box-arrow-up-right"></i>
                            Abrir vídeo
                        </button>
                    </div>
                </div>
            </div>
        `;
        elements.videoInfo.innerHTML = html;
    }

    function buildFormatsTable(data) {
        const allFormats = data.formats || [];
        const videoFormats = data.video_formats || [];
        const audioFormats = data.audio_formats || [];

        const formats = [];

        const seen = new Set();

        function addFormat(f) {
            const key = f.format_id || Math.random().toString();
            if (seen.has(key)) return;
            seen.add(key);
            const type = getVideoType(f);
            const typeClass =
                type === "Vídeo + Áudio"
                    ? "tag-both"
                    : type === "Vídeo"
                    ? "tag-video"
                    : "tag-audio";
            formats.push({
                formatId: f.format_id || "N/A",
                type,
                typeClass,
                resolution: getResolutionLabel(f),
                vcodec: f.vcodec && f.vcodec !== "none" ? f.vcodec : "-",
                acodec: f.acodec && f.acodec !== "none" ? f.acodec : "-",
                fps: f.fps || "-",
                ext: f.ext || "?",
                size: formatFileSize(f.filesize),
            });
        }

        allFormats.forEach(addFormat);

        if (formats.length === 0) {
            return `<div class="empty-state">
                <i class="bi bi-inbox"></i>
                <p>Nenhum formato disponível.</p>
            </div>`;
        }

        let rows = formats
            .map(
                (f) => `
            <tr>
                <td><span class="format-tag ${f.typeClass}">${f.type}</span></td>
                <td>${f.resolution}</td>
                <td>${f.vcodec}</td>
                <td>${f.fps}</td>
                <td>${f.ext}</td>
                <td>${f.size}</td>
                <td>
                    <button class="btn btn-sm btn-primary download-format-btn"
                            data-format-id="${f.formatId}"
                            style="white-space: nowrap;">
                        <i class="bi bi-download"></i>
                        Gerar Download
                    </button>
                </td>
            </tr>
        `
            )
            .join("");

        return `
            <h3><i class="bi bi-table"></i> Formatos disponíveis</h3>
            <div class="table-responsive">
                <table>
                    <thead>
                        <tr>
                            <th>Tipo</th>
                            <th>Resolução</th>
                            <th>Codec de Vídeo</th>
                            <th>FPS</th>
                            <th>Ext.</th>
                            <th>Tamanho</th>
                            <th>Ação</th>
                        </tr>
                    </thead>
                    <tbody>${rows}</tbody>
                </table>
            </div>
        `;
    }

    function escapeHtml(text) {
        if (!text) return "";
        const div = document.createElement("div");
        div.textContent = text;
        return div.innerHTML;
    }

    function showError(message) {
        elements.videoInfo.innerHTML = `
            <div class="error-state glass" style="border-radius: var(--radius); padding: 40px;">
                <i class="bi bi-exclamation-triangle-fill"></i>
                <h3 style="margin-bottom: 8px; color: var(--error);">Erro</h3>
                <p>${escapeHtml(message)}</p>
            </div>
        `;
    }

    async function handleGenerateDownload(formatId) {
        if (!currentVideoUrl) {
            showToast("URL do vídeo não encontrada.", "error");
            return;
        }

        currentFormatId = formatId;
        elements.downloadBtn.disabled = true;
        elements.downloadBtn.innerHTML =
            '<span class="spinner"></span> Gerando...';
        elements.downloadSection.style.display = "none";
        elements.downloadSection.classList.remove("visible");

        try {
            const data = await api.getDownloadLink(currentVideoUrl, formatId);
            currentDownloadUrl = data.download_url || "";

            if (!currentDownloadUrl) {
                throw new Error("URL de download não encontrada.");
            }

            elements.downloadUrlDisplay.textContent = currentDownloadUrl;
            elements.downloadSection.style.display = "block";
            elements.downloadSection.classList.add("visible");

            elements.downloadBtn.disabled = false;
            elements.downloadBtn.innerHTML =
                '<i class="bi bi-download"></i> Baixar Vídeo';

            saveToHistory({
                title: currentVideoTitle,
                thumbnail: currentThumbnail,
                url: currentVideoUrl,
                resolution: formatId,
                downloadUrl: currentDownloadUrl,
            });

            renderHistory();
            showToast("Link de download gerado!", "success");
        } catch (err) {
            elements.downloadSection.style.display = "none";
            elements.downloadSection.classList.remove("visible");
            showToast(err.message, "error");
            elements.downloadBtn.disabled = false;
            elements.downloadBtn.innerHTML =
                '<i class="bi bi-download"></i> Baixar Vídeo';
        }
    }

    function handleDownload() {
        if (currentDownloadUrl) {
            const a = document.createElement("a");
            a.href = currentDownloadUrl;
            a.target = "_blank";
            a.rel = "noopener noreferrer";
            a.download = currentVideoTitle
                ? `${currentVideoTitle}.mp4`
                : "video.mp4";
            document.body.appendChild(a);
            a.click();
            a.remove();
        }
    }

    function renderHistory() {
        const history = getHistory();
        if (history.length === 0) {
            elements.historyList.innerHTML = `
                <div class="empty-state">
                    <i class="bi bi-clock-history"></i>
                    <p>Nenhum download ainda.</p>
                </div>
            `;
            return;
        }

        elements.historyList.innerHTML = history
            .map(
                (item) => `
            <div class="history-item" data-url="${escapeHtml(
                item.downloadUrl || ""
            )}">
                <img
                    src="${escapeHtml(item.thumbnail || "")}"
                    alt=""
                    loading="lazy"
                    onerror="this.src='data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%2248%22 height=%2236%22 fill=%22%234a4a6a%22%3E%3Crect width=%2248%22 height=%2236%22/%3E%3C/svg%3E'"
                />
                <div class="history-info">
                    <div class="history-title">${escapeHtml(
                        item.title || "Sem título"
                    )}</div>
                    <div class="history-meta">${
                        item.resolution || ""
                    } &middot; ${new Date(
                    item.timestamp
                ).toLocaleDateString("pt-BR")}</div>
                </div>
                <button class="history-action"
                        onclick="event.stopPropagation(); copyToClipboard('${escapeHtml(
                            item.downloadUrl || ""
                        )}')"
                        title="Copiar link">
                    <i class="bi bi-clipboard"></i>
                </button>
            </div>
        `
            )
            .join("");

        elements.historyList.querySelectorAll(".history-item").forEach((el) => {
            el.addEventListener("click", function () {
                const url = this.dataset.url;
                if (url) {
                    currentDownloadUrl = url;
                    elements.downloadUrlDisplay.textContent = url;
                    elements.downloadSection.style.display = "block";
                    elements.downloadSection.classList.add("visible");
                    elements.downloadBtn.disabled = false;
                    elements.downloadBtn.innerHTML =
                        '<i class="bi bi-download"></i> Baixar Vídeo';
                    showToast("Link restaurado do histórico!", "info");
                }
            });
        });
    }

    async function handlePaste() {
        try {
            const text = await navigator.clipboard.readText();
            elements.urlInput.value = text;
            showToast("URL colada!", "info");
        } catch {
            showToast(
                "Não foi possível acessar a área de transferência.",
                "warning"
            );
        }
    }

    function handleClear() {
        elements.urlInput.value = "";
        elements.urlInput.focus();
        elements.videoInfo.innerHTML = "";
        elements.downloadSection.style.display = "none";
        elements.downloadSection.classList.remove("visible");
        currentVideoUrl = "";
        currentVideoTitle = "";
        currentThumbnail = "";
        currentDownloadUrl = "";
        currentFormatId = "";
    }

    elements.form.addEventListener("submit", handleSearch);
    elements.themeToggle.addEventListener("click", toggleTheme);
    elements.pasteBtn.addEventListener("click", handlePaste);
    elements.clearBtn.addEventListener("click", handleClear);
    elements.downloadBtn.addEventListener("click", handleDownload);

    elements.copyLinkBtn.addEventListener("click", function () {
        if (currentDownloadUrl) copyToClipboard(currentDownloadUrl);
    });

    elements.shareBtn.addEventListener("click", function () {
        if (currentDownloadUrl) shareLink(currentDownloadUrl);
    });

    elements.clearHistoryBtn.addEventListener("click", function () {
        clearHistory();
        renderHistory();
        showToast("Histórico limpo!", "success");
    });

    elements.videoInfo.addEventListener("click", function (e) {
        const btn = e.target.closest(".download-format-btn");
        if (btn) {
            const formatId = btn.dataset.formatId;
            handleGenerateDownload(formatId);
        }
    });

    document.addEventListener("keydown", function (e) {
        if (e.key === "Escape") handleClear();
    });

    initTheme();
    renderHistory();

    const savedUrl = sessionStorage.getItem("vd-last-url");
    if (savedUrl) {
        elements.urlInput.value = savedUrl;
    }

    elements.urlInput.addEventListener("input", function () {
        sessionStorage.setItem("vd-last-url", this.value);
    });

})();
