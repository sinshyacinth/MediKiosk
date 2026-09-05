const API_BASE = "http://127.0.0.1:8000/api";

async function api(path, options = {}) {
    const {
        method = "GET",
        body,
        isForm = false
    } = options;

    const headers = {};

    const token = localStorage.getItem("mk_token");

    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }

    if (!isForm && body !== undefined) {
        headers["Content-Type"] = "application/json";
    }

    const response = await fetch(`${API_BASE}${path}`, {
        method,
        headers,
        body: isForm
            ? body
            : body !== undefined
                ? JSON.stringify(body)
                : undefined
    });

    if (!response.ok) {
        let message = `API request failed: ${response.status}`;

        try {
            const data = await response.json();

            if (data.detail) {
                message =
                    typeof data.detail === "string"
                        ? data.detail
                        : JSON.stringify(data.detail);
            }
        } catch (_) {}

        throw new Error(message);
    }

    if (response.status === 204) {
        return null;
    }

    return response.json();
}

function getToken() {
    return localStorage.getItem("mk_token");
}

function setToken(token) {
    localStorage.setItem("mk_token", token);
}

function clearToken() {
    localStorage.removeItem("mk_token");
    localStorage.removeItem("mk_session_id");
}