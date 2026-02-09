/**
 * Cliente HTTP centralizado para la API de ContadorMX.
 */
const API = {
    baseURL: '/api',
    token: localStorage.getItem('access_token'),
    refreshToken: localStorage.getItem('refresh_token'),

    setTokens(access, refresh) {
        this.token = access;
        this.refreshToken = refresh;
        localStorage.setItem('access_token', access);
        localStorage.setItem('refresh_token', refresh);
    },

    clearTokens() {
        this.token = null;
        this.refreshToken = null;
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
    },

    async request(method, path, body = null) {
        const headers = { 'Content-Type': 'application/json' };
        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        const opts = { method, headers };
        if (body) opts.body = JSON.stringify(body);

        let response = await fetch(`${this.baseURL}${path}`, opts);

        // Si el token expiro, intentar refresh
        if (response.status === 401 && this.refreshToken) {
            const refreshed = await this.tryRefresh();
            if (refreshed) {
                headers['Authorization'] = `Bearer ${this.token}`;
                opts.headers = headers;
                response = await fetch(`${this.baseURL}${path}`, opts);
            }
        }

        if (!response.ok) {
            const error = await response.json().catch(() => ({ detail: 'Error de red' }));
            throw new Error(error.detail || `Error ${response.status}`);
        }

        return response.json();
    },

    async tryRefresh() {
        try {
            const res = await fetch(`${this.baseURL}/auth/refresh`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ refresh_token: this.refreshToken }),
            });
            if (res.ok) {
                const data = await res.json();
                this.setTokens(data.access_token, data.refresh_token);
                return true;
            }
        } catch (e) {
            // Refresh fallo
        }
        this.clearTokens();
        return false;
    },

    get(path) { return this.request('GET', path); },
    post(path, body) { return this.request('POST', path, body); },
    put(path, body) { return this.request('PUT', path, body); },
    delete(path) { return this.request('DELETE', path); },
};
