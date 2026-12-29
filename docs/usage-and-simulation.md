# Installation, Usage & Real-Time Simulation Guide

This guide covers how to set up your environment, fetch Git LFS files, run the real-time peer-to-peer UAV authentication simulations, reproduce the Google Colab preprocessing/training notebooks, and operate the ArduPilot data-collection pipeline.

---

## 1. Prerequisites & Installation

### Clone the Repository (with Git LFS)

Several large binary artifacts (such as `Addaptative_dataset.npy` and training `history.npy` files) are tracked with **Git LFS**. Make sure Git LFS is installed before or after cloning:

```bash
git lfs install
git clone git@github.com:Ayoub-BOUCHACHIA/master-2-drone-authentification.git
cd master-2-drone-authentification
git lfs pull
```

### Python Environment

The trained `.h5` models were exported with **TensorFlow / Keras `2.6.0`**. Creating a dedicated virtual environment (or Conda environment) with Python `3.7–3.9` and TensorFlow `2.6` is recommended for maximum compatibility with the saved Keras checkpoints.

#### Core dependencies (Training, Preprocessing, Visualization & Real-Time Simulation)

```bash
pip install tensorflow==2.6.0 numpy pandas scikit-learn matplotlib tqdm gmplot colorit keyboard
```

#### Additional dependencies (Automated Flight Data Collection only)

Required only if you intend to generate new simulated missions via `collecte de données/`:

- **Linux environment** with `xterm` and `mono` (for running ArduPilot Mission Planner)
- **ArduPilot Mission Planner** (`MissionPlanner.exe`)
- Python packages:

```bash
pip install dronekit dronekit-sitl pymavlink MAVProxy
```

---

## 2. Running the Real-Time Authentication Simulation

The folder `Simulation d'authentification en temps réel/` simulates two UAV peers communicating over a local TCP socket (`localhost:1234`) and mutually authenticating each other at 1 Hz using the pre-trained discriminator models.

### Approach 1: Adaptive Matrix (Dense GAN — Recommended)

1. Open **two terminals** inside `Simulation d'authentification en temps réel/`:

   ```bash
   cd "Simulation d'authentification en temps réel"
   ```

2. **Terminal 1 — Start UAV 2 (TCP Server):**

   ```bash
   python drone_2.py
   ```

   By default, `drone_2.py` binds to port `1234` and streams a **legitimate** mission from `exemples_séquence_comportement/real/data_behavior_3.csv`.

3. **Terminal 2 — Start UAV 1 (TCP Client):**

   ```bash
   python drone_1.py
   ```

   By default, `drone_1.py` connects to port `1234` and streams a **counterfeit/anomalous** mission from `exemples_séquence_comportement/fake/data_behavior_2.csv`.

#### What Happens During Execution

1. Both scripts exchange an initial window of **24 traces** (`data[3:27]`, `;`-delimited).
2. `Authenticat_AdaptaMat` (`models/ModelAdapt.py`) translates each peer's coordinates to the reference origin in `models/parameters/parameters.json`, applies Min-Max normalization, and runs `discriminator.h5`.
3. Every second (`time.sleep(1)`), each peer sends its next telemetry trace (`data[27:]`). The sliding window drops the oldest trace (`adaptative_matrice[1:]`), appends the new trace, and prints:
   - **Green:** `authentication validated with probability <p> (execution time : <t> ...)` when `p > 0.5`.
   - **Red:** `authentication refused with probability <p>` followed by immediate session termination (`exit()`) when `p <= 0.5`.

#### Testing Legitimate vs. Spoofed Scenarios

In `drone_1.py` and `drone_2.py`, the input trajectory CSV is loaded near the top of the file:

- **Legitimate samples:** `./exemples_séquence_comportement/real/data_behavior_1.csv` through `data_behavior_3.csv`
- **Counterfeit/fake samples:** `./exemples_séquence_comportement/fake/data_behavior_1.csv` through `data_behavior_3.csv`

You can inspect the matching interactive map HTML files (`map_real_1..3.html`, `map_fake_1..3.html`) in any web browser to visualize each test trajectory.

---

### Approach 2: LSTM GAN Simulation

From `Simulation d'authentification en temps réel/`:

1. **Terminal 1 (Server):**

   ```bash
   python drone_LSTM_2.py
   ```

2. **Terminal 2 (Client):**

   ```bash
   python drone_LSTM_1.py
   ```

Both scripts exchange an initial sequence of **12 traces** (`data[3:15]`), initialize `Authenticat_LSTM` (`models/ModelLSTM.py`) with `models/LSTM_gan_model/LSTM_discriminator.h5`, and stream subsequent traces (`data[15:]`) at 1 Hz.

---

## 3. Trajectory Geographic Translation Demo

To see how a flight path collected in one geographic area is mapped onto the reference region before inference:

- Inspect `Simulation d'authentification en temps réel/TRANSLATION/translate.py`.
- It reads a mission CSV, computes the origin shift against `parameters.json["translat"]`, and generates two Google Maps HTML visualizations:
  - `TRANSLATION/path/map_old_path.html` (original location)
  - `TRANSLATION/path/map_new_path.html` (translated into the reference region)

*(Pre-generated HTML outputs are already included in `TRANSLATION/path/`.)*

---

## 4. Reproducing Preprocessing & GAN Training (Google Colab)

The notebooks in `authentication model-dense-lastVersion/` and `authentication model-LSTM-lastVersion/` were authored for **Google Colab with Google Drive mounted** at `/content/drive/MyDrive/authentication model/`.

### Adaptive Matrix (Dense GAN) Pipeline

1. **Data Preprocessing:** Open `authentication model-dense-lastVersion/preprocesssing_Addaptative_aproche.ipynb` to load the 687 Region 1 CSVs, export `panda_dataset.csv`, `panda_dataset_normalize.csv`, `parameters.json`, and build `Addaptative_dataset.npy` (`(146575, 24, 6, 1)`).
2. **Exploratory Analysis:** Open `authentication model-dense-lastVersion/data_analysis.ipynb` to inspect raw and normalized distributions.
3. **Training & Evaluation:** Open `authentication model-dense-lastVersion/training_dense_model.ipynb` with a Colab GPU runtime enabled. The notebook trains the Dense GAN (`epochs=2000`, `batch_size=256`, saving every `10` epochs), evaluates test accuracy, plots generator/discriminator loss & accuracy curves, and renders generated trajectories via `gmplot`.

### LSTM GAN Pipeline

1. **Data Preprocessing:** Open `authentication model-LSTM-lastVersion/preprocessing_LSTM_aproche.ipynb` to generate prefix sub-paths (`163,038` sequences), pad with `-10`, and export the LSTM dataset.
2. **Training & Evaluation:** Open `authentication model-LSTM-lastVersion/training_LSTM_model.ipynb` with a Colab GPU runtime to train the LSTM GAN (`epochs=1000`, `batch_size=256`) and inspect generated trajectories.

---

## 5. Running the Automated Data Collection Pipeline

The scripts inside `collecte de données/` automate continuous mission generation in ArduPilot SITL:

1. Ensure `dronekit-sitl`, `mavproxy.py`, `xterm`, `mono`, and `MissionPlanner.exe` are installed on Linux.
2. Initialize `collecte de données/logs.data` with the starting integer mission ID (e.g., `1`).
3. Ensure the target output directory (e.g., `legitimate/region_3/`) exists inside `collecte de données/`.
4. Run:

   ```bash
   cd "collecte de données"
   python extractor.py
   ```

For each iteration, `extractor.py` launches SITL, MAVProxy, and Mission Planner in `xterm` windows, selects 2–5 random waypoints within the chosen Algiers bounding box, flies the mission in `AUTO` mode, records 1 Hz telemetry to `data_trace_<id>.csv`, updates `logs.data`, and terminates the simulator windows before starting the next mission.

---

## 6. Known Platform & Environment Notes

Because this repository preserves the original Master 2 research code as submitted, keep the following environment details in mind when running scripts locally:

| Area | Detail |
| :--- | :--- |
| **Windows path separators in simulation models** | `models/ModelAdapt.py`, `models/ModelLSTM.py`, and `TRANSLATION/translate.py` use Windows-style backslashes (`models\parameters\parameters.json`, `models\dense_gan_model\discriminator.h5`, `models\LSTM_gan_model\LSTM_discriminator.h5`). They work directly on Windows when run from `Simulation d'authentification en temps réel/`; on Linux/macOS, adapt the path separators locally if needed. |
| **Hardcoded personal/Colab paths** | Notebooks point to `/content/drive/MyDrive/authentication model/...`; `draw_path.ipynb` and `TRANSLATION/translate.py` reference a local Windows Dropbox path; `collecte de données/utils/lunsher.py` references `/home/abroot/Desktop/extractData/utils/...` and `~/Desktop/MissionPlanner-latest/MissionPlanner.exe`. Update these paths in your local environment before executing. |
| **Git LFS files** | Five `.npy` files (`Addaptative_dataset.npy` and four `history.npy` files) are stored as Git LFS pointers. Run `git lfs pull` before loading them with `numpy.load`. |
| **Console timing label** | `drone_1.py` and `drone_2.py` compute `end - start` using `time.time()` (which returns seconds) while printing `"ms"` in the log string — interpret the reported numeric value as seconds. |
| **LSTM real-time state update** | In `models/ModelLSTM.py`, the line appending `new_trace` to `self.sequence` during `authenticate(new_trace=...)` is commented out in the preserved thesis code, so `ModelLSTM.py` serves primarily as an experimental prototype alongside the recommended `ModelAdapt.py` implementation. |
| **Root permissions for `keyboard` on Linux** | The `drone_*.py` scripts import `keyboard` (unused at runtime), which may require installing `keyboard` even though no key hooks are called. |
