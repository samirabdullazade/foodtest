# AI Food Analyzer — Software Engineering Wrapper (Topic 2)

This repository contains the production-grade software engineering infrastructure wrapped around the provided AI Vision-Language Model (VLM) for final evaluation.

## 🚀 Key Engineering Implementations
- **Typed Configurations**: Handled securely via `pydantic-settings` bounding `.env` variables at runtime initialization.
- **Bounded Concurrency**: Accelerated multi-ingredient nutritional data collection using `asyncio.gather` strict-bounded by `asyncio.Semaphore(5)`.
- **Relational Persistence**: Automated analytical trace mapping and low-latency local storage with a 24-hour Time-To-Live (TTL) caching layer via SQLAlchemy and `aiosqlite`.
- **Advanced Telemetry**: Automated performance diagnostics logging execution millisecond latency markers to `data/app.log`.
- **System Robustness**: Isolated component error containment with multi-tiered exponential backoff retries via `tenacity`.

---

## 📦 Production Isolation (Docker Setup)

To containerize and launch the asynchronous application environment end-to-end:

```bash
# Build isolated container layer
docker build -t food-analyzer .

# Spin up production container mounting system environment boundaries
docker run --env-file .env -p 8000:8000 food-analyzer
```

---

## 🔬 Test Executions (100% Offline)

All unit boundaries, file mutations, content schemas, and mock repositories operate fully network-isolated:

```bash
# Execute structural and contract test fixtures
python -m pytest tests/ -v
```

---

## 🛠️ Interface Invocation Matrix

### 1. Interactive Swager API UI
Once the container environment resolves, navigate to:
👉 **http://127.0.0**

### 2. Tabulated Command Line Execution
```bash
python -m src.cli analyze data/broccoli_egg.png
```
