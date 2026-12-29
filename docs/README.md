# Documentation — Machine Learning for UAV Network Authentication

Welcome to the English documentation for **Machine Learning for UAV Network Authentication** (*Machine Learning pour l'authentification des réseaux UAVs*), a Master 2 final-year thesis project (PFE) defended in September 2021 at the **University of Science and Technology Houari Boumediene (USTHB)**, Faculty of Electronics and Computer Science, Department of Computer Science (Intelligent Computer Systems — SII21/2021).

This documentation provides a complete technical guide to the research methodology, dataset collection pipeline, neural network architectures, experimental benchmarks, and real-time peer-to-peer authentication simulation included in this repository.

---

## Documentation Index

| Guide | Description |
| :--- | :--- |
| [System Architecture & Protocol](architecture.md) | Problem statement, threat model (identity spoofing in ad-hoc multi-UAV networks), decentralized continuous authentication protocol, GAN formulation, and comparison of the Adaptive Matrix and LSTM approaches. |
| [Dataset & Preprocessing](dataset-and-preprocessing.md) | Automated DroneKit-SITL / MAVProxy / Mission Planner data-collection workflow, flight regions, CSV schema, geographic translation, Min-Max normalization, and approach-specific dataset shaping. |
| [Models & Experimental Results](models-and-results.md) | Detailed layer-by-layer Generator and Discriminator architectures for both GAN models, hyperparameters, training setup, quantitative benchmark results, convergence analysis, and future perspectives. |
| [Installation, Usage & Simulation](usage-and-simulation.md) | Environment prerequisites, Git LFS setup, step-by-step instructions for running the real-time TCP authentication simulation, trajectory translation, Colab notebooks, and automated data collection, plus known environment caveats. |
| [Repository Structure](repository-structure.md) | Complete annotated map of every directory, script, notebook, saved model, dataset, and academic artifact in this repository. |

---

## Academic Artifacts (Original French)

In addition to the English documentation in `docs/`, the repository includes the original Master 2 defense documents at the project root:

- [`mémoire.pdf`](../mémoire.pdf) — Complete Master 2 thesis manuscript (4 chapters, 110 pages, in French).
- [`page de garde mémoire.pdf`](../page%20de%20garde%20m%C3%A9moire.pdf) — Official USTHB thesis cover page.
- [`présentation.pptx`](../présentation.pptx) — Master 2 thesis defense slides (33 slides, in French).

---

## Quick Project Summary

- **Goal:** Authenticate UAVs in decentralized, ad-hoc multi-UAV networks in real time without relying on a central Ground Control Station (GCS) or heavy cryptographic computations.
- **Core Idea:** Continuously verify a communicating peer's identity from its live 6-dimensional flight behavior (`altitude`, `pitch`, `yaw`, `roll`, `longitude`, `latitude`) using the **Discriminator** of a **Generative Adversarial Network (GAN)** trained exclusively on legitimate flight traces.
- **Best Model:** The **Adaptive Matrix (Dense GAN, `K = 24`)** discriminator reaches **98.05% accuracy** (`0.0683` loss) with sub-second (`<< 1 s`) inference latency, substantially outperforming the variable-length **LSTM GAN** baseline (**50% accuracy** due to adversarial training stagnation).

---

## Related Root Files

- [`README.md`](../README.md) — Project overview and quick start.
- [`CONTRIBUTING.md`](../CONTRIBUTING.md) — Guidelines for contributing to this repository.
- [`CONTRIBUTORS.md`](../CONTRIBUTORS.md) — Authors, supervisors, jury members, and contributor acknowledgments.
- [`LICENSE`](../LICENSE) — MIT License.
