# Machine Learning for UAV Network Authentication

[![Master 2 Thesis](https://img.shields.io/badge/Master%202%20Thesis-USTHB%20(2021)-blue.svg)](mémoire.pdf)
[![Framework](https://img.shields.io/badge/TensorFlow%20%2F%20Keras-2.6-orange.svg)](docs/models-and-results.md)
[![Simulator](https://img.shields.io/badge/ArduPilot%20SITL-DroneKit-green.svg)](docs/dataset-and-preprocessing.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Original French Title:** *Machine Learning pour l'authentification des réseaux UAVs*
> **Institution:** University of Science and Technology Houari Boumediene (USTHB), Faculty of Electronics and Computer Science, Department of Computer Science — Master 2 in Intelligent Computer Systems (*Systèmes Informatiques Intelligents*, SII21/2021), defended September 2021.

A **real-time, decentralized, behavior-based authentication system** for ad-hoc multi-UAV (FANET) networks powered by **Generative Adversarial Networks (GANs)**. Instead of relying on a central Ground Control Station (GCS) or computationally heavy cryptographic protocols, each UAV continuously authenticates communicating peers in real time by evaluating their 6-dimensional flight behavior telemetry (`altitude`, `pitch`, `yaw`, `roll`, `longitude`, `latitude`) using a lightweight onboard **GAN Discriminator**.

---

## Key Highlights

- **Decentralized Ad-Hoc Operation:** Eliminates single points of failure by running authentication locally on each UAV peer with no central server required during flight.
- **No Attack Dataset Required for Training:** Uses GAN adversarial learning trained solely on legitimate simulated flight traces — the Generator synthesizes counterfeit trajectories while the Discriminator learns to detect spoofing and hijacking anomalies.
- **Automated Realistic Data Collection:** Includes a full ArduPilot Software-In-The-Loop (**DroneKit-SITL + MAVProxy + Mission Planner**) pipeline that collected **687 legitimate missions** (`163,038` 1 Hz telemetry traces) in Region 1 and **607 missions** in Region 2.
- **Region-Agnostic Deployment:** Applies geographic origin translation (`parameters.json`) and Min-Max normalization so models trained on one geographic area can authenticate flights anywhere in the world.
- **Two Benchmarked Architectures:** Compares an **Adaptive Matrix (Dense GAN, `K = 24`)** sliding-window model against a variable-length **LSTM GAN** model, complete with a real-time peer-to-peer TCP authentication simulation.

---

## System Overview

```mermaid
flowchart LR
    A["ArduPilot SITL\n& DroneKit\n(Data Collection)"] --> B["Translation &\nMin-Max Scaling\n(Preprocessing)"]
    B --> C["Offline GAN Training\nGenerator (G) vs.\nDiscriminator (D)"]
    C -->|"Deploy Discriminator D\n+ parameters.json"| D["Peer-to-Peer UAV\nReal-Time Auth\n(TCP / Ad-Hoc, 1 Hz)"]
```

---

## Experimental Results Summary

Results reported in **Chapter 4 (Table 4.1)** of [`mémoire.pdf`](mémoire.pdf) and [`présentation.pptx`](présentation.pptx) (70% train / 30% test split, trained on Google Colab GPU):

| Approach | Train / Test Samples | Epochs | Accuracy | Loss | Training Time | Inference Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Adaptive Matrix (Dense GAN, `K = 24`)** | `102,602` / `43,973` | `1,100` | **98.05%** | **0.0683** | ~2 h | `<< 1 s` |
| **Recurrent Sequence (LSTM GAN)** | `114,126` / `48,912` | `60` | 50.00% | 0 *(stagnated)* | ~5 h | `<< 1 s` |

The **Adaptive Matrix (Dense GAN)** model is the recommended authentication model: compact (`~5.4 MB` `.h5` checkpoint), constant `O(24)` memory footprint per peer, sub-second inference latency, and **98.05%** test accuracy.

---

## Documentation

Complete English technical documentation is available in [`docs/`](docs/README.md):

| Document | Contents |
| :--- | :--- |
| [Documentation Index](docs/README.md) | Overview and navigation hub |
| [System Architecture & Protocol](docs/architecture.md) | Threat model, mutual continuous authentication protocol, GAN formulation, and approach comparison |
| [Dataset & Preprocessing](docs/dataset-and-preprocessing.md) | ArduPilot SITL collection pipeline, CSV schema, origin translation, Min-Max normalization, and sequence shaping |
| [Models & Experimental Results](docs/models-and-results.md) | Layer-by-layer Generator & Discriminator architectures, training hyperparameters, benchmarks, and perspectives |
| [Installation, Usage & Simulation](docs/usage-and-simulation.md) | Environment setup, Git LFS instructions, real-time TCP simulation walkthrough, Colab notebooks, and environment caveats |
| [Repository Structure](docs/repository-structure.md) | Annotated map of every directory, script, notebook, model artifact, and academic document |

---

## Quick Start

### 1. Clone with Git LFS

```bash
git lfs install
git clone git@github.com:Ayoub-BOUCHACHIA/master-2-drone-authentification.git
cd master-2-drone-authentification
git lfs pull
```

### 2. Install Python Dependencies

```bash
pip install tensorflow==2.6.0 numpy pandas scikit-learn matplotlib tqdm gmplot colorit keyboard
```

### 3. Run the Real-Time Authentication Simulation (Adaptive Matrix)

Open two terminals in `Simulation d'authentification en temps réel/`:

```bash
# Terminal 1 — UAV 2 (Server, legitimate behavior sequence)
cd "Simulation d'authentification en temps réel"
python drone_2.py
```

```bash
# Terminal 2 — UAV 1 (Client, fake/spoofed behavior sequence)
cd "Simulation d'authentification en temps réel"
python drone_1.py
```

> See [Installation, Usage & Simulation](docs/usage-and-simulation.md) for platform notes (including Windows vs. Linux path separators in the original thesis scripts), LSTM simulation commands, Google Colab reproduction, and ArduPilot data collection.

---

## Academic Documents (Original French)

- **Full Master 2 Thesis:** [`mémoire.pdf`](mémoire.pdf)
- **Official Thesis Cover Page:** [`page de garde mémoire.pdf`](page%20de%20garde%20m%C3%A9moire.pdf)
- **Defense Presentation:** [`présentation.pptx`](présentation.pptx)

---

## Citation

If you reference this thesis, dataset, or authentication approach in academic work, please cite:

```bibtex
@mastersthesis{bouchachia2021uavauth,
  author  = {Bouchachia, Ayoub and Ghemari, Charaf Eddine},
  title   = {Machine Learning pour l'authentification des r{\'e}seaux UAVs (Machine Learning for UAV Network Authentication)},
  school  = {Universit{\'e} des Sciences et de la Technologie Houari Boumediene (USTHB)},
  address = {Algiers, Algeria},
  year    = {2021},
  month   = sep,
  note    = {Master 2 Thesis, Intelligent Computer Systems (SII21/2021), supervised by B. Zebbane and S. Medjadba}
}
```

---

## Authors & Contributing

- **Authors:** [Ayoub BOUCHACHIA](https://github.com/Ayoub-BOUCHACHIA) & [Charaf Eddine GHEMARI](https://dz.linkedin.com/in/charaf-eddine-ghemari)
- **Supervisors:** [Mme Bahia ZEBBANE](https://dz.linkedin.com/in/bahia-zebbane-28a009153) & Mme S. MEDJADBA (USTHB)
- See [`CONTRIBUTORS.md`](CONTRIBUTORS.md) for full academic credits and acknowledgments.
- Interested in contributing? Please read [`CONTRIBUTING.md`](CONTRIBUTING.md) before opening an issue or Pull Request.

---

## License

This project is licensed under the **MIT License** — see the [`LICENSE`](LICENSE) file for details.
