# Dataset Collection & Preprocessing Pipeline

This document describes how realistic UAV flight behavior traces were generated and collected, the exact file and column schemas in the repository, and the preprocessing transformations applied before training and real-time inference.

---

## 1. Automated Flight Data Collection (`collecte de données/`)

Because real-world multi-UAV flight telemetry datasets with repeatable mission profiles are scarce and costly to acquire safely, legitimate flight behavior was collected using an automated Software-In-The-Loop (SITL) simulation stack based on **ArduPilot**.

### Simulation Stack

| Component | Script / Tool | Role |
| :--- | :--- | :--- |
| **ArduCopter SITL** | `collecte de données/utils/lunsher_drone_kit_sitl.py` (`dronekit-sitl copter --home=...`) | Simulates realistic quadcopter flight dynamics and autopilot physics. |
| **MAVProxy** | `collecte de données/utils/lunsher_mavproxy.py` (`mavproxy.py`) | Routes MAVLink streams from TCP `127.0.0.1:5760` (SITL `127.0.0.1:5501`) to UDP outputs `14550`, `14551`, and `14552`. |
| **Mission Planner** | `collecte de données/utils/lunsher_mission_planner.py` (`mono MissionPlanner.exe`) | Visual Ground Control Station (GCS) monitoring mission execution. |
| **Mission Orchestrator** | `collecte de données/extractor.py` | Randomly generates waypoints inside configured geographic regions and loops mission runs, tracking mission IDs in `logs.data`. |
| **DroneKit Telemetry Recorder** | `collecte de données/utils/lunsher.py` & `utils/process.py` (`Drone_manager`) | Connects via `udp:127.0.0.1:14552`, uploads `MAV_CMD_NAV_TAKEOFF` + `MAV_CMD_NAV_WAYPOINT` commands, arms in `GUIDED` mode, takes off to `10 m`, switches to `AUTO` mode, and logs telemetry every `1 second`. |

### Geographic Collection Regions

`extractor.py` defines three bounding regions in **Algiers, Algeria**, with random mission waypoint counts between **2 and 5 points** and random target altitudes between **10 m and 15 m**:

| Region | Start Coordinates (`lat, lon`) | Latitude Bounds | Longitude Bounds | Location Context |
| :--- | :--- | :--- | :--- | :--- |
| **Region 1** | `36.7159467, 3.1843998` | `36.7125` – `36.7175` | `3.1815` – `3.1865` | USTHB / Bab Ezzouar, Algiers |
| **Region 2** | `36.7447549, 3.0699704` | `36.7415` – `36.7465` | `3.0665` – `3.0715` | Central-East Algiers |
| **Region 3** | `36.7741960, 3.0563188` | `36.7715` – `36.7765` | `3.0535` – `3.0585` | Grande Poste / Algiers Center |

*(Note: In `extractor.py`, the dictionary keys `long_top`/`long_bottom` store latitude bounds ~`36.71–36.77` and `lat_left`/`lat_right` store longitude bounds ~`3.05–3.18`.)*

---

## 2. Dataset Inventory

The repository stores the collected flight traces and derived datasets across the following directories:

| Location | Contents | Count / Size |
| :--- | :--- | :--- |
| `data/legitimate/region_1/` | Raw legitimate mission CSVs (`data_trace_1.csv` – `data_trace_687.csv`) | **687 missions** |
| `data/legitimate/region_2/` | Raw legitimate mission CSVs (`region_2`) | **607 missions** |
| `collecte de données/legitimate/region_1/` | Mirror of collected Region 1 missions | **687 missions** |
| `collecte de données/legitimate/region_2/` | Mirror of collected Region 2 missions | **607 missions** |
| `authentication model-dense-lastVersion/dataset/` | Training input copy of Region 1 missions | **687 missions** |
| `authentication model-LSTM-lastVersion/dataset/` | Training input copy of Region 1 missions | **687 missions** |
| `*/data_after_preprcessing/panda_dataset.csv` | Concatenated raw telemetry table across Region 1 | **163,038 rows** (+ 1 header) |
| `*/data_after_preprcessing/panda_dataset_normalize.csv` | Min-Max normalized telemetry table | **163,038 rows** (+ 1 header) |
| `authentication model-dense-lastVersion/data_after_preprcessing/Addaptative_dataset.npy` | Sliding-window `(24, 6, 1)` dataset (**Git LFS**, ~168.8 MB) | **146,575 matrices** |
| `authentication model-LSTM-lastVersion/data_after_preprcessing/lstm_dataset.npz` | Compressed padded variable-length sequence dataset (~20.7 MB) | **163,038 sequences** |
| `Simulation d'authentification en temps réel/exemples_séquence_comportement/real/` | 3 legitimate behavior sequences (`data_behavior_1..3.csv`) + Google Maps HTML plots | 3 CSV + 3 HTML |
| `Simulation d'authentification en temps réel/exemples_séquence_comportement/fake/` | 3 synthetic/anomalous behavior sequences (`data_behavior_1..3.csv`) + Google Maps HTML plots | 3 CSV + 3 HTML |

### Key Dataset Statistics (Region 1 Training Corpus)

- **Total missions:** 687 flight sequences
- **Total telemetry traces:** 163,038 individual 1 Hz records
- **Average mission length:** ~240 traces per mission
- **Maximum mission length:** 474 traces

---

## 3. Telemetry Features & CSV Schema

Each mission CSV file follows a 3-line header followed by 1 Hz behavioral trace rows:

```csv
position_start_x,position_start_y,position_end_x,position_end_y,type
3.1843996,36.7159474,3.1842972,36.7159715
attitude,pitch,yaw,roll,lon,lat
9.5,0.007539723068475723,0.23839285969734192,0.0006156140007078648,3.1843996,36.7159474
9.79,0.010969581082463264,0.047033000737428665,-0.05177369713783264,3.1843998,36.715947
```

- **Line 1:** Metadata header (`position_start_x,position_start_y,position_end_x,position_end_y,type`).
- **Line 2:** Mission start `(lon, lat)` and end `(lon, lat)` coordinates.
- **Line 3:** Trace column header.
- **Lines 4+ (`data[3:]`):** One 6-dimensional telemetry vector per second.

### The 6 Behavioral Attributes

| Index | Telemetry Signal | Unit | Source in `collecte de données/utils/lunsher.py` |
| :---: | :--- | :--- | :--- |
| `0` | **Altitude** | Meters (`m`) | `vehicle.location.global_relative_frame.alt` |
| `1` | **Pitch** | Radians (`rad`) | `vehicle.attitude.pitch` |
| `2` | **Yaw / Roll** *(see note below)* | Radians (`rad`) | `vehicle.attitude.yaw` |
| `3` | **Roll / Yaw** *(see note below)* | Radians (`rad`) | `vehicle.attitude.roll` |
| `4` | **Longitude** | Decimal degrees (`°`) | `vehicle.location.global_relative_frame.lon` |
| `5` | **Latitude** | Decimal degrees (`°`) | `vehicle.location.global_relative_frame.lat` |

> **Important Schema Note (Existing Code Behavior):**
> 1. In raw collected CSV files (`lunsher.py`), column `0` is labeled `attitude` in the CSV header, although it stores **relative altitude** (`alt`, ~9.5–15.03 m).
> 2. Raw collected CSVs write `[alt, pitch, yaw, roll, lon, lat]` (index `2` spans `[-π, +π]` radians, i.e., heading/yaw; index `3` spans `[-0.21, +0.21]` radians, i.e., bank/roll). The preprocessing notebooks and `ModelAdapt.py` / `ModelLSTM.py` assign DataFrame/parameter keys `['altitude', 'pitch', 'roll', 'yaw', 'longtitude', 'latitude']` to indices `0..5` consistently across both training and real-time inference, so feature-index alignment remains internally consistent between training and deployment.

---

## 4. Preprocessing Pipeline

Preprocessing runs in **two general stages** shared by both approaches, followed by **one approach-specific shaping stage**.

### Stage 1: Geographic Origin Translation

Because UAVs can execute missions anywhere in the world while models are trained on a single bounded region, raw GPS coordinates `(lon, lat)` are translated into the training reference region prior to normalization:

1. Given a flight sequence starting at $(lon_0, lat_0)$ and the reference anchor $(lon_{\text{ref}}, lat_{\text{ref}})$ stored in `parameters.json` under `"translat"`:

$$\Delta lon = lon_0 - lon_{\text{ref}}, \qquad \Delta lat = lat_0 - lat_{\text{ref}}$$

2. Every trace $t_i$ in the sequence is shifted by the same offset:

$$lon'_i = lon_i - \Delta lon, \qquad lat'_i = lat_i - \Delta lat$$

This preserves relative path geometry, headings, and displacements while mapping trajectories from any geographic region into the model's learned spatial domain. A standalone demonstration is provided in `Simulation d'authentification en temps réel/TRANSLATION/translate.py` (which outputs `map_old_path.html` and `map_new_path.html`).

### Stage 2: Min-Max Normalization

Each of the 6 behavioral features is linearly scaled into $[0, 1]$ using the training corpus minimum and maximum bounds:

$$x_{\text{norm}} = \frac{x - x_{\min}}{x_{\max} - x_{\min}}$$

The exact bounds and translation anchors are saved in `parameters.json` so inference applies the exact same transformation as training:

| Feature Key in `parameters.json` | Training Parameters (`authentication model-dense-lastVersion/data_after_preprcessing/parameters.json`) | Real-Time Simulation Parameters (`Simulation d'authentification en temps réel/models/parameters/parameters.json`) |
| :--- | :--- | :--- |
| `alt` (`min` / `max`) | `9.5` / `15.03` | `9.5` / `15.03` |
| `pitch` (`min` / `max`) | `-0.3267` / `0.1350` | `-0.3269` / `0.1365` |
| `roll` (`min` / `max`, col 2) | `-3.1416` / `3.1416` | `-3.1416` / `3.1416` |
| `yaw` (`min` / `max`, col 3) | `-0.2139` / `0.2158` | `-0.2137` / `0.2120` |
| `lon` (`min` / `max`) | `3.18149` / `3.18650` | `3.05350` / `3.05850` |
| `lat` (`min` / `max`) | `36.71251` / `36.71751` | `36.77149` / `36.77650` |
| `translat` (`lon`, `lat`) | `3.1843996`, `36.7159462` (Region 1 — USTHB) | `3.0563187`, `36.7741965` (Region 3 — Algiers) |

### Stage 3: Approach-Specific Dataset Construction

#### Approach 1 — Adaptive Matrix (`preprocesssing_Addaptative_aproche.ipynb`)

- Applies a sliding window of length `K = 24` across each normalized mission of length $L$:
  - Extracts $L - 24$ consecutive overlapping windows per mission.
  - Each sample has shape **`(24, 6, 1)`** (`float32`).
- Total generated samples: **146,575** adaptive matrices.
- Saved as `Addaptative_dataset.npy`.

#### Approach 2 — LSTM Variable-Length Sequences (`preprocessing_LSTM_aproche.ipynb`)

- Extracts all progressive prefix sub-paths (`extract_subpath`) from each mission: `[t_0]`, `[t_0, t_1]`, ..., `[t_0, ..., t_{L-1}]`.
- Total generated samples: **163,038** variable-length behavioral sequences.
- Right-pads shorter sequences up to the maximum sequence length (`474` traces) using the sentinel vector **`[-10, -10, -10, -10, -10, -10]`**, which is ignored during forward/backward passes by the Keras `Masking(mask_value=-10)` input layer.
- Saved as `lstm_dataset.npz` (`.npy` in Colab).

---

## 5. Exploratory Data Analysis & Trajectory Visualization

The repository includes several visualization notebooks and pre-rendered HTML/PNG artifacts:

- **Statistical & distribution analysis:** `data_analysis.ipynb` (in both model directories) plots boxplots, 2D scatter plots (`latitude` vs. `longitude`, `pitch`/`roll`/`yaw` pairs), and 3D attitude scatter plots before and after normalization.
- **Google Maps trajectory plotting (`gmplot`):**
  - `draw_path.ipynb` — Plots raw mission CSV paths and region bounding polygons to interactive HTML maps.
  - `authentication model-*/drawing_path/real_path/*.ipynb` — Renders real flight paths and adaptive/LSTM path segments.
  - `path_LSTM/` — 339 HTML maps (`map1.html` – `map339.html`) of trajectories generated by the LSTM GAN generator.
  - `path_genertated/dense/` & `colab/gan dense/` — Screenshots illustrating how Dense GAN generated trajectories evolve across training epochs (epochs 250, 500, and 1000) compared against `colab/real_path.PNG`.
