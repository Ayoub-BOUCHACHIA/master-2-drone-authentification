# Neural Network Architectures & Experimental Results

This document details the Generative Adversarial Network (GAN) architectures implemented for both authentication approaches, their training configurations, the benchmark results reported in Chapter 4 of the Master 2 thesis, and future research perspectives.

---

## 1. Training Configuration Overview

Both models were implemented in Python with **TensorFlow / Keras** (saved checkpoints built with Keras `2.6.0`) and trained on **Google Colab GPUs**. Each dataset was split **70% training / 30% testing** using `sklearn.model_selection.train_test_split(..., test_size=0.3, random_state=25)`.

| Setting | Approach 1: Adaptive Matrix (Dense GAN) | Approach 2: Recurrent Sequence (LSTM GAN) |
| :--- | :--- | :--- |
| **Input Sample Shape** | `(24, 6, 1)` | `(None, 6)` padded with `-10` (Generator outputs `(500, 6)`) |
| **Latent Noise Vector (`z`)** | $\mathcal{N}(0, 1)^{100}$ (`latent_dim = 100`) | $\mathcal{N}(0, 1)^{100}$ (`latent_dim = 100`) |
| **Total Samples** | 146,575 | 163,038 |
| **Training Set (70%)** | 102,602 | 114,126 |
| **Test Set (30%)** | 43,973 | 48,912 |
| **Loss Function** | `binary_crossentropy` | `binary_crossentropy` |
| **Optimizer** | `Adam(learning_rate=0.0002, beta_1=0.5)` | `RMSprop(learning_rate=0.01)` |
| **Batch Size** | `256` | `256` |
| **Trained Epochs (Reported)** | `1,100` | `60` |
| **Checkpoint Save Interval** | Every `10` epochs | Every `10` epochs |
| **Decision Threshold** | `p > 0.5` (Legitimate) / `p <= 0.5` (Refused) | `p > 0.5` (Legitimate) / `p <= 0.5` (Refused) |

---

## 2. Approach 1: Adaptive Matrix (Dense GAN)

Implementation: `authentication model-dense-lastVersion/training_dense_model.ipynb`
Deployed Discriminator: `Simulation d'authentification en temps réel/models/dense_gan_model/discriminator.h5`

### Generator (`G`) Architecture

A 7-layer Multi-Layer Perceptron (MLP) mapping a 100-dimensional Gaussian noise vector `z` into a synthetic `(24, 6, 1)` normalized adaptive behavior matrix:

| Layer | Type | Units / Shape | Activation / Normalization |
| :---: | :--- | :--- | :--- |
| Input | Latent Vector `z` | `(100,)` | — |
| 1 | `Dense` | `128` | `LeakyReLU(alpha=0.2)` + `BatchNormalization` |
| 2 | `Dense` | `256` | `LeakyReLU(alpha=0.2)` *(+ BatchNorm in thesis Fig. 4.7)* |
| 3 | `Dense` | `512` | `LeakyReLU(alpha=0.2)` + `BatchNormalization` |
| 4 | `Dense` | `512` | `LeakyReLU(alpha=0.2)` *(+ BatchNorm in thesis Fig. 4.7)* |
| 5 | `Dense` | `1024` | `LeakyReLU(alpha=0.2)` + `BatchNormalization` |
| 6 | `Dense` | `1024` | `LeakyReLU(alpha=0.2)` *(+ BatchNorm in thesis Fig. 4.7)* |
| 7 | `Dense` | `144` (`24 × 6 × 1`) | `sigmoid` (bounds output to `[0, 1]`) |
| Output | `Reshape` | `(24, 6, 1)` | — |

### Discriminator (`D`) Architecture

An MLP binary classifier taking a `(24, 6, 1)` behavior matrix, flattening it to a 144-element vector, and outputting the probability that the behavior belongs to a legitimate UAV:

| Layer | Type | Units / Output Shape | Activation |
| :---: | :--- | :--- | :--- |
| Input | `Flatten` | `(144,)` from `(24, 6, 1)` | — |
| 1 | `Dense` | `256` | `LeakyReLU(alpha=0.2)` |
| 2 | `Dense` | `512` | `LeakyReLU(alpha=0.2)` |
| 3 | `Dense` | `1024` | `LeakyReLU(alpha=0.2)` |
| 4 | `Dense` | `512` | `LeakyReLU(alpha=0.2)` |
| 5 | `Dense` | `256` | `LeakyReLU(alpha=0.2)` |
| Output | `Dense` | `1` | `sigmoid` |

> **Implementation Note:** The 6-Dense-layer pyramid above (`256 → 512 → 1024 → 512 → 256 → 1`) matches **Figure 4.8 of the thesis** and the deployed **`discriminator.h5`** checkpoint (`5.4 MB`). The latest `training_dense_model.ipynb` notebook contains an additional intermediate `Dense(512)` layer before `Dense(1024)`. At real-time inference (`models/ModelAdapt.py`), `discriminator.h5` is wrapped inside a `Sequential` model preceded by `Masking(mask_value=-10, input_shape=(24, 6, 1))`.

---

## 3. Approach 2: Recurrent Sequence (LSTM GAN)

Implementation: `authentication model-LSTM-lastVersion/training_LSTM_model.ipynb`
Deployed Discriminator: `Simulation d'authentification en temps réel/models/LSTM_gan_model/LSTM_discriminator.h5`

### Generator (`G`) Architecture

A 7-layer Dense MLP that generates fixed-horizon synthetic sequences of `500` traces (chosen to exceed the longest real mission of `474` traces):

| Layer | Type | Units / Output Shape | Activation |
| :---: | :--- | :--- | :--- |
| Input | Latent Vector `z` | `(100,)` | — |
| 1 | `Dense` | `128` | `LeakyReLU(alpha=0.2)` |
| 2 | `Dense` | `256` | `LeakyReLU(alpha=0.2)` |
| 3 | `Dense` | `512` | `LeakyReLU(alpha=0.2)` |
| 4 | `Dense` | `512` | `LeakyReLU(alpha=0.2)` |
| 5 | `Dense` | `1024` | `LeakyReLU(alpha=0.2)` |
| 6 | `Dense` | `1024` | `LeakyReLU(alpha=0.2)` |
| 7 | `Dense` | `3000` (`500 × 6`) | `sigmoid` |
| Output | `Reshape` | `(500, 6)` | — |

### Discriminator (`D`) Architecture

A recurrent-plus-dense classifier designed to ingest variable-length behavioral sequences `(None, 6)` while ignoring `-10` padding:

| Layer | Type | Units / Output Shape | Activation |
| :---: | :--- | :--- | :--- |
| Input | `Masking` | `(None, 6)` (`mask_value=-10`) | — |
| 1 | `LSTM` *(thesis Fig. 4.10)* | `128` (`return_sequences=True`) | `tanh` |
| 2 | `LSTM` | `256` (`return_sequences=True` in `.h5`) | `tanh` |
| 3 | `LSTM` | `512` (`return_sequences=False`) | `tanh` |
| 4 | `Dense` | `512` | `LeakyReLU(alpha=0.2)` |
| 5 | `Dense` | `1024` | `LeakyReLU(alpha=0.2)` |
| 6 | `Dense` | `512` | `LeakyReLU(alpha=0.2)` |
| 7 | `Dense` | `256` | `LeakyReLU(alpha=0.2)` |
| Output | `Dense` | `1` | `sigmoid` |

> **Implementation Note:** Thesis Figure 4.10 describes three stacked LSTM layers (`128 → 256 → 512`), whereas the serialized `LSTM_discriminator.h5` checkpoint (`54.3 MB`) uses two stacked LSTM layers (`LSTM(256, return_sequences=True)` → `LSTM(512, return_sequences=False)`) followed by the four Dense layers (`512 → 1024 → 512 → 256 → 1`).

---

## 4. Quantitative Benchmark Results

The following results correspond directly to **Table 4.1** of `mémoire.pdf` (Chapter 4, Section 4.6) and **Slide 26** of `présentation.pptx`:

| Metric | Adaptive Matrix (Dense GAN, `K = 24`) | LSTM GAN |
| :--- | :---: | :---: |
| **Training Set Size** | `102,602` samples | `114,126` samples |
| **Test Set Size** | `43,973` samples | `48,912` samples |
| **Training Epochs** | `1,100` | `60` |
| **Discriminator Accuracy** | **98.05%** | 50.00% |
| **Discriminator Loss** | **0.0683** | 0 *(stagnated)* |
| **Total Training Time (Colab GPU)** | **~2 hours** | ~5 hours |
| **Real-Time Prediction Latency** | **`<< 1 s`** | `<< 1 s` |
| **Model Checkpoint Size (`.h5`)** | **~5.4 MB** | ~54.3 MB |

---

## 5. Discussion & Analysis

### Adaptive Matrix (Dense GAN) — Strong Convergence
- **Adversarial dynamics:** Over 1,100 epochs (Figures 4.11 & 4.12 of the thesis), the generator and discriminator losses oscillate competitively while discriminator accuracy steadily climbs past 95% and reaches **98.05%** (`0.0683` loss).
- **Generated trajectory quality:** Visual inspection of generated trajectories at epochs 250, 500, and 1,000 (`path_genertated/dense/` and `colab/gan dense/`) confirms that the generator progressively learns realistic, spatially coherent flight segments.
- **Deployment suitability:** With a compact ~5.4 MB footprint, constant `O(24)` memory per peer, and sub-second prediction latency, the Adaptive Matrix discriminator is well-suited for real-time onboard UAV execution.

### LSTM GAN — Convergence Stagnation
- **Training behavior:** Across multiple tested architectures (Figures 4.13 & 4.14 of the thesis), training stagnated quickly — discriminator accuracy collapsed to **50%** (equivalent to random guessing) despite taking ~5 hours for just 60 epochs due to recurrent backpropagation across 500-step sequences.
- **Root causes identified in the thesis:** The high-dimensional dense generator output (`500 × 6 = 3,000` values), heavy padding of short prefixes up to `474` steps, and adversarial instability with `RMSprop(lr=0.01)` prevented stable minimax convergence.

---

## 6. Conclusions & Future Perspectives

As highlighted in the General Conclusion of the thesis (`mémoire.pdf`, Chapter 4 & General Conclusion):

1. **Richer behavioral features:** Expanding the 6 kinematic attributes to incorporate **airspeed/groundspeed**, **onboard resource-access telemetry**, and **inter-message communication timing statistics** can further increase authentication robustness and reduce false positives/negatives.
2. **Hybrid ML + Cryptography:** Combining this continuous behavioral authentication layer with lightweight cryptographic primitives can provide defense-in-depth (cryptographic identity binding + continuous behavioral anomaly detection against hijacked/compromised legitimate nodes).
3. **Improved sequence modeling:** Exploring alternative recurrent/attention architectures (e.g., WGAN-GP, 1D-CNN, GRU, or Transformer discriminators with recurrent generators and lower learning rates) could address the LSTM GAN convergence bottleneck.
