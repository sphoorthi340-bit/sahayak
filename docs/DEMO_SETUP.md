# Local software demonstration

The demo generates synthetic incidents through the same SQLite and alert-stream pipeline as field reports. Use a dedicated database so the simulation stays separate from hardware testing.

## Start the app

Follow the [local setup](../README.md#run-the-local-software-demo). The development server proxies API requests to `http://127.0.0.1:8000` by default. To use another backend port, set `SAHAYAK_API_ORIGIN` before starting Vite. Use `npm run dev -- --host` for deliberate LAN binding and set `SAHAYAK_ALLOWED_HOSTS` to a comma-separated list when using a named local host.

To run both the built dashboard and API on one origin, run `npm ci` and `npm run build` from `frontend/` before starting the backend. FastAPI serves `frontend/dist/` at its own address when the directory exists.

1. Open the dashboard and select **Info**.
2. Select **Start software simulation**.
3. Open **Citizen** to see synthetic reports arrive. The banner labels the feed as containing simulated alerts.
4. Try **Practice Emergency Drill** to see the bundled drill content.

An empty `SERIAL_PORT` disables serial input. Set `SAHAYAK_DB_PATH` to a separate database file for the demo. Local Ollama is optional. Review the [prototype limits](../README.md#limits) before sharing the demo.
