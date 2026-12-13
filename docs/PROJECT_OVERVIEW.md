# Project overview

Sahayak is a local emergency-reporting prototype built around ESP32 field nodes and a laptop or edge computer. Field devices generate reports about configurable hazards. A base-station ESP32 receives ESP-NOW traffic and forwards the event over serial to FastAPI.

The backend persists normalized alerts in SQLite and streams updates to the React PWA. The app provides different operational views, bundled practice drills, and optional model-assisted guidance through a local Ollama instance. Synthetic incidents are labeled in the dashboard and can be generated with the hardware disconnected.

- [System architecture](ARCHITECTURE.md)
- [Local demo guide](DEMO_SETUP.md)
- [Verified capabilities and limits](../README.md#limits)
