# Sahayak

Repository owner: [S Shashank Sphoorthi](https://github.com/sphoorthi340-bit).

Sahayak is a disaster-communication prototype built for the Gemma 4 Good hackathon. The ESP32 firmware uses ESP-NOW for field reports. A FastAPI gateway reads base-station serial data, stores incidents in SQLite, and streams updates to a React dashboard for citizens, leaders, and responders.

| Component | Repository path |
| --- | --- |
| ESP32 field and base-station sketches | `hardware/` |
| Serial gateway, alert API, SSE, and local model integration | `backend/` |
| Dashboard, PWA shell, and offline drills | `frontend/` |


## Account-free incident drill

![Existing React dashboard running a sample incident](docs/preview/incident-1440.png)

Start a fictional incident and switch between Citizen, Leader and Responder. Replay reconnect repeats the same report IDs so the existing merge path can demonstrate deduplication. Reset/refresh clears this browser document's state. No messages reach real responders.

```sh
cd frontend
npm ci
VITE_SHOWCASE_DEMO=true SAHAYAK_BASE_PATH=/ npm run build
npm run preview -- --host 0.0.0.0
```

```mermaid
flowchart LR
  Hardware[Original ESP-NOW] --> Serial[Serial gateway]
  Serial --> API[FastAPI and SQLite]
  API --> SSE[Server event stream]
  SSE --> React[Existing React role widgets]
  Drill[Fictional browser drill] --> Merge[Same alert merge by ID]
  Merge --> React
```

| Mode | Implementation | Boundary |
|---|---|---|
| Original local app | ESP-NOW / serial, FastAPI, SQLite, React | Run locally; backend state is not isolated for a public multi-user host |
| Public offline drill | Same React widgets, explicit build-time sample transport | Browser-local state, fictional reports, no AI/serial/backend requests |

Nineteen backend tests pass locally. The drill store checks two consecutive IDs, reconnect replay and independent stores. Browser role navigation and replay pass with no script errors; 1440 and 390 px emulated captures are included. Hosted backend reconnection, stale network recovery and server-side visitor isolation remain open; the static drill does not claim them.

The existing portfolio Pages site will distribute the explicit demo build at `/Tech-Portfolio-Website/demos/incident/`. PWA service-worker registration is disabled for this build so it cannot intercept another portfolio path. Normal builds retain the existing PWA and backend configuration. Rollback restores the previous catalogue artifact. Source: `frontend/src/demo/`, `frontend/App.jsx`, `backend/tests/`.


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
