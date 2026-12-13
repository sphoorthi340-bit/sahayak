# Sahayak

Repository owner: [S Shashank Sphoorthi](https://github.com/sphoorthi340-bit).

Sahayak is a disaster-communication prototype built for the Gemma 4 Good hackathon. The ESP32 firmware uses ESP-NOW for field reports. A FastAPI gateway reads base-station serial data, stores incidents in SQLite, and streams updates to a React dashboard for citizens, leaders, and responders.

| Component | Repository path |
| --- | --- |
| ESP32 field and base-station sketches | `hardware/` |
| Serial gateway, alert API, SSE, and local model integration | `backend/` |
| Dashboard, PWA shell, and offline drills | `frontend/` |

## Run the local software demo

Use Python 3.11 and Node.js 20.19 or newer. The simulator and prerecorded drills run without ESP32 boards or a model. Install Ollama and load `gemma4:e4b` to try model-generated guidance.

```sh
cd backend
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
SERIAL_PORT= SAHAYAK_DB_PATH=sahayak-demo.db uvicorn main:app
```

In another terminal, from the repository root:

```sh
cd frontend
npm ci
npm run dev
```

Open [localhost:5173](http://localhost:5173). In **Info**, select **Start software simulation**. The app labels the resulting alerts as simulated. See the [demo guide](docs/DEMO_SETUP.md) for the built frontend and environment options.

## Verify

From `backend/`, activate the environment, install `pytest`, and run `python -m pytest -q`. From `frontend/`, run `npm ci` and `npm run build`. The tests use temporary SQLite databases.

For physical bring-up, review [architecture](docs/ARCHITECTURE.md), [the ESP32 base-station sketch](hardware/base_station/base_station.ino), and [the field-node sketch](hardware/field_node.ino). Install the required Arduino libraries and confirm the firmware's board identity, pins, and serial port against the actual hardware.

## Limits

The dashboard and local model are prototype aids. Physical range, delivery under outages, and response safety need independent validation. Offline guidance depends on the content already bundled or cached. The role screens demonstrate interface flows and provide no server-side access control. Run the API on a trusted local machine.

[MIT license](LICENSE)
