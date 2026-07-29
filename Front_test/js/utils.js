function formatDuration(seconds) {
    if (!seconds || seconds <= 0) return "0:00";
    const h = Math.floor(seconds / 3600);
    const m = Math.floor((seconds % 3600) / 60);
    const s = Math.floor(seconds % 60);
    if (h > 0) {
        return `${h}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
    }
    return `${m}:${String(s).padStart(2, "0")}`;
}

function formatFileSize(bytes) {
    if (!bytes || bytes <= 0) return "Desconhecido";
    const units = ["B", "KB", "MB", "GB"];
    let i = 0;
    let size = bytes;
    while (size >= 1024 && i < units.length - 1) {
        size /= 1024;
        i++;
    }
    return `${size.toFixed(i === 0 ? 0 : 1)} ${units[i]}`;
}

function getPlatform(url) {
    if (!url) return "";
    if (url.includes("youtube.com") || url.includes("youtu.be")) return "YouTube";
    if (url.includes("vimeo.com")) return "Vimeo";
    if (url.includes("dailymotion.com")) return "Dailymotion";
    if (url.includes("twitch.tv")) return "Twitch";
    if (url.includes("facebook.com") || url.includes("fb.watch")) return "Facebook";
    if (url.includes("instagram.com")) return "Instagram";
    if (url.includes("tiktok.com")) return "TikTok";
    if (url.includes("x.com") || url.includes("twitter.com")) return "X / Twitter";
    return "Desconhecida";
}

function getVideoType(format) {
    const hasVideo = format.vcodec && format.vcodec !== "none";
    const hasAudio = format.acodec && format.acodec !== "none";
    if (hasVideo && hasAudio) return "Vídeo + Áudio";
    if (hasVideo) return "Vídeo";
    if (hasAudio) return "Áudio";
    return "Desconhecido";
}

function getResolutionLabel(format) {
    if (format.height && format.width) {
        return `${format.width}x${format.height}`;
    }
    if (format.format_note) {
        if (/p/i.test(format.format_note)) return format.format_note;
        return `${format.format_note}`;
    }
    if (format.height) return `${format.height}p`;
    return "N/A";
}

function showToast(message, type = "info", duration = 4000) {
    const container = document.getElementById("toast-container");
    if (!container) return;

    const icons = {
        success: "bi-check-circle-fill",
        error: "bi-exclamation-triangle-fill",
        info: "bi-info-circle-fill",
        warning: "bi-exclamation-circle-fill",
    };

    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `
        <i class="bi ${icons[type] || icons.info}"></i>
        <span>${message}</span>
        <button class="toast-close" onclick="this.parentElement.remove()">&times;</button>
    `;
    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = "0";
        toast.style.transform = "translateX(100%)";
        setTimeout(() => toast.remove(), 300);
    }, duration);
}

async function copyToClipboard(text) {
    try {
        await navigator.clipboard.writeText(text);
        showToast("Link copiado!", "success");
    } catch {
        const textarea = document.createElement("textarea");
        textarea.value = text;
        textarea.style.position = "fixed";
        textarea.style.opacity = "0";
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand("copy");
        textarea.remove();
        showToast("Link copiado!", "success");
    }
}

function saveToHistory(entry) {
    let history = JSON.parse(localStorage.getItem("downloadHistory") || "[]");
    entry.id = Date.now();
    entry.timestamp = new Date().toISOString();
    history.unshift(entry);
    if (history.length > 20) history = history.slice(0, 20);
    localStorage.setItem("downloadHistory", JSON.stringify(history));
}

function getHistory() {
    return JSON.parse(localStorage.getItem("downloadHistory") || "[]");
}

function clearHistory() {
    localStorage.removeItem("downloadHistory");
}

function showSkeleton() {
    const container = document.getElementById("video-info");
    if (!container) return;
    container.innerHTML = `
        <div class="skeleton">
            <div class="skeleton-thumbnail"></div>
            <div class="skeleton-content">
                <div class="skeleton-line w-75"></div>
                <div class="skeleton-line w-50"></div>
                <div class="skeleton-line w-25"></div>
            </div>
        </div>
        <div class="skeleton-table">
            <div class="skeleton-line w-100"></div>
            <div class="skeleton-line w-100"></div>
            <div class="skeleton-line w-100"></div>
            <div class="skeleton-line w-100"></div>
        </div>
    `;
}

function hideSkeleton() {
    const container = document.getElementById("video-info");
    if (!container) return;
    const skeletons = container.querySelectorAll(".skeleton, .skeleton-table");
    skeletons.forEach((el) => el.remove());
}

function openInNewTab(url) {
    if (url) window.open(url, "_blank", "noopener,noreferrer");
}

function shareLink(url) {
    if (navigator.share) {
        navigator.share({ url }).catch(() => {});
    } else {
        copyToClipboard(url);
    }
}
