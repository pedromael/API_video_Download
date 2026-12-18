const defaultApiBaseUrl =
    window.location.protocol === "http:" || window.location.protocol === "https:"
        ? `${window.location.protocol}//${window.location.hostname}:5000/api`
        : "http://localhost:5000/api";

const API_BASE_URL = window.API_BASE_URL || defaultApiBaseUrl;
