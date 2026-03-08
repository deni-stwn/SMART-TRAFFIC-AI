/**
 * Smart Traffic AI — Shared Application Logic
 * WebSocket connection and utility functions
 */

/**
 * Connect to the traffic WebSocket and call onMessage with parsed data.
 * Automatically reconnects on disconnect.
 */
function connectWebSocket(onMessage) {
    let ws;
    let reconnectAttempts = 0;
    const maxReconnectDelay = 10000;

    function connect() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        ws = new WebSocket(`${protocol}//${window.location.host}/ws`);

        ws.onopen = () => {
            console.log('[WS] Connected');
            reconnectAttempts = 0;
        };

        ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                onMessage(data);
            } catch (e) {
                console.error('[WS] Parse error:', e);
            }
        };

        ws.onclose = () => {
            console.log('[WS] Disconnected, reconnecting...');
            const delay = Math.min(1000 * Math.pow(2, reconnectAttempts), maxReconnectDelay);
            reconnectAttempts++;
            setTimeout(connect, delay);
        };

        ws.onerror = (err) => {
            console.error('[WS] Error:', err);
            ws.close();
        };
    }

    connect();
    return ws;
}

/**
 * Format a timestamp to a short time string.
 */
function formatTime(isoString) {
    return new Date(isoString).toLocaleTimeString();
}
