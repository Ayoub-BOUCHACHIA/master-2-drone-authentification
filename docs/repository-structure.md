# Repository Structure

This document maps every directory and key file in the repository, explaining its purpose in the overall Master 2 thesis workflow.

---

## Top-Level Directory Tree

```text
master-2-drone-authentification/
├── .github/
│   └── pull_request_template.md               # GitHub Pull Request template
├── docs/                                      # English technical documentation
│   ├── README.md                              # Documentation index
│   ├── architecture.md                        # System architecture & auth protocol
│   ├── dataset-and-preprocessing.md           # Data collection, schema & preprocessing
│   ├── models-and-results.md                  # GAN architectures & thesis benchmarks
│   ├── usage-and-simulation.md                # Setup, simulation & Colab runbook
│   └── repository-structure.md                # This file
├── collecte de données/                       # Automated ArduPilot SITL data collection
│   ├── extractor.py                           # Main multi-mission data-collection loop
│   ├── logs.data                              # Mission ID counter checkpoint
│   ├── legitimate/
│   │   ├── region_1/                          # 687 collected mission CSVs (USTHB / Algiers)
│   │   └── region_2/                          # 607 collected mission CSVs (Algiers Region 2)
│   └── utils/
│       ├── lunsher.py                         # Orchestrates SITL, MAVProxy, Mission Planner & CSV export
│       ├── lunsher_drone_kit_sitl.py          # Launches dronekit-sitl in xterm
│       ├── lunsher_mavproxy.py                # Launches MAVProxy MAVLink router in xterm
│       ├── lunsher_mission_planner.py         # Launches Mission Planner via Mono in xterm
│       └── process.py                         # Drone_manager class (arm, takeoff, waypoint missions)
├── data/
│   └── legitimate/
│       ├── region_1/                          # 687 raw mission CSVs (Region 1)
│       └── region_2/                          # 607 raw mission CSVs (Region 2)
├── authentication model-dense-lastVersion/    # Approach 1: Adaptive Matrix (Dense GAN)
│   ├── preprocesssing_Addaptative_aproche.ipynb  # Normalization & (24, 6, 1) sliding-window builder
│   ├── training_dense_model.ipynb             # Dense GAN definition, Colab training & evaluation
│   ├── data_analysis.ipynb                    # EDA boxplots & 2D/3D attitude scatter plots
│   ├── dataset/                               # 687 input mission CSVs
│   ├── data_after_preprcessing/
│   │   ├── Addaptative_dataset.npy            # 146,575 matrices (24, 6, 1) [Git LFS]
│   │   ├── panda_dataset.csv                  # 163,038 raw telemetry rows
│   │   ├── panda_dataset_normalize.csv        # 163,038 Min-Max normalized rows
│   │   └── parameters.json                    # Min/max bounds & Region 1 translation anchor
│   ├── drawing_path/
│   │   ├── real_path/                         # Notebooks to render real & segmented paths
│   │   └── generated_path/generated_path_dense/
│   └── saving_dir/gan_save_file/dense_gan_model/
│       ├── discriminator.h5                   # Saved Keras Discriminator (5.4 MB)
│       ├── discriminator_dense_model/         # TensorFlow SavedModel (Discriminator)
│       ├── generator_dense_model/             # TensorFlow SavedModel (Generator)
│       ├── combined_dense_model/              # TensorFlow SavedModel (Combined GAN)
│       └── history.npy                        # Training loss & accuracy history [Git LFS]
├── authentication model-LSTM-lastVersion/     # Approach 2: Recurrent Sequence (LSTM GAN)
│   ├── preprocessing_LSTM_aproche.ipynb       # Normalization, prefix sub-paths & -10 padding
│   ├── training_LSTM_model.ipynb              # LSTM GAN definition, Colab training & evaluation
│   ├── data_analysis.ipynb                    # EDA plots
│   ├── dataset/                               # 687 input mission CSVs
│   ├── data_after_preprcessing/
│   │   ├── lstm_dataset.npz                   # 163,038 padded sequences (20.7 MB)
│   │   ├── panda_dataset.csv                  # 163,038 raw telemetry rows
│   │   └── panda_dataset_normalize.csv        # 163,038 Min-Max normalized rows
│   ├── drawing_path/
│   │   ├── real_path/                         # Notebooks to render real & LSTM prefix paths
│   │   └── generated_path/generated_path_LSTM/
│   └── saving_dir/gan_save_file/LSTM_gan_model/
│       ├── LSTM_discriminator.h5              # Saved Keras LSTM Discriminator (54.3 MB)
│       ├── discriminator_LSTM_model/          # TensorFlow SavedModel (Discriminator)
│       ├── generator_LSTM_model/              # TensorFlow SavedModel (Generator)
│       └── history.npy                        # Training history [Git LFS]
├── Simulation d'authentification en temps réel/  # Real-time peer-to-peer TCP simulation
│   ├── drone_1.py                             # Adaptive Matrix UAV client (localhost:1234)
│   ├── drone_2.py                             # Adaptive Matrix UAV server (localhost:1234)
│   ├── drone_LSTM_1.py                        # LSTM GAN UAV client (localhost:1234)
│   ├── drone_LSTM_2.py                        # LSTM GAN UAV server (localhost:1234)
│   ├── models/
│   │   ├── ModelAdapt.py                      # Authenticat_AdaptaMat real-time inference class
│   │   ├── ModelLSTM.py                       # Authenticat_LSTM real-time inference class
│   │   ├── parameters/parameters.json         # Min/max normalization & translation parameters
│   │   ├── dense_gan_model/                   # Deployed Dense GAN models & discriminator.h5
│   │   └── LSTM_gan_model/                    # Deployed LSTM GAN models & LSTM_discriminator.h5
│   ├── exemples_séquence_comportement/
│   │   ├── real/                              # 3 legitimate test CSVs + HTML Google Map plots
│   │   └── fake/                              # 3 fake/anomalous test CSVs + HTML Google Map plots
│   └── TRANSLATION/
│       ├── translate.py                       # Trajectory origin translation script
│       └── path/                              # map_old_path.html & map_new_path.html
├── colab/                                     # Training visualization screenshots from Google Colab
│   ├── real_path.PNG                          # Reference legitimate trajectory plot
│   └── gan dense/                             # Dense GAN generated path snapshots across epochs
├── path_genertated/
│   └── dense/                                 # Dense GAN generated paths at epochs 250, 500, 1000
├── path_LSTM/                                 # 339 HTML map visualizations of LSTM GAN outputs
├── draw_path.ipynb                            # Standalone gmplot path & region polygon notebook
├── mémoire.pdf                                # Full Master 2 thesis manuscript (French, 110 pages)
├── page de garde mémoire.pdf                  # Official USTHB Master 2 thesis cover page
├── présentation.pptx                          # Thesis defense presentation (French, 33 slides)
├── README.md                                  # Root repository overview (English)
├── CONTRIBUTING.md                            # Contribution guidelines
├── CONTRIBUTORS.md                            # Thesis authors, supervisors, jury & contributors
└── LICENSE                                    # MIT License
```

---

## Module Dependency Overview

```mermaid
flowchart TD
    COL["collecte de données/\n(SITL + DroneKit)"] -->|"Raw mission CSVs"| DATA["data/legitimate/"]
    DATA -->|"Region 1 (687 missions)"| DENSE["authentication model-dense-lastVersion/\n(Adaptive Matrix Dense GAN)"]
    DATA -->|"Region 1 (687 missions)"| LSTM["authentication model-LSTM-lastVersion/\n(Recurrent LSTM GAN)"]
    DENSE -->|"discriminator.h5 + parameters.json"| SIM["Simulation d'authentification en temps réel/\n(drone_1/2.py, ModelAdapt.py)"]
    LSTM -->|"LSTM_discriminator.h5"| SIM2["Simulation d'authentification en temps réel/\n(drone_LSTM_1/2.py, ModelLSTM.py)"]
    DENSE -->|"Generated paths"| VIS["path_genertated/dense/ & colab/"]
    LSTM -->|"Generated paths"| VIS2["path_LSTM/"]
```

---

## Git LFS-Tracked Files

The following 5 files are stored via Git LFS (`git lfs pull` is required to materialize their binary contents):

1. `authentication model-dense-lastVersion/data_after_preprcessing/Addaptative_dataset.npy` (~168.8 MB)
2. `authentication model-dense-lastVersion/saving_dir/gan_save_file/dense_gan_model/history.npy`
3. `authentication model-LSTM-lastVersion/saving_dir/gan_save_file/LSTM_gan_model/history.npy`
4. `Simulation d'authentification en temps réel/models/dense_gan_model/history.npy`
5. `Simulation d'authentification en temps réel/models/LSTM_gan_model/history.npy`
