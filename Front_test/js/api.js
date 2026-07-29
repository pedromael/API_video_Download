class DownloaderAPI {
    constructor(baseUrl) {
        this.baseUrl = baseUrl;
    }

    async getVideoInfo(url) {
        const response = await fetch(`${this.baseUrl}/info`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ url }),
            signal: AbortSignal.timeout(35000),
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.error || "Erro ao buscar informações do vídeo.");
        }

        return data;
    }

    async getDownloadLink(url, formatId) {
        const response = await fetch(`${this.baseUrl}/download`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ url, format_id: formatId }),
            signal: AbortSignal.timeout(35000),
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.error || "Erro ao gerar link de download.");
        }

        return data;
    }
}
