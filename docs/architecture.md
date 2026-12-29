# System Architecture & Authentication Protocol

This document explains the research motivation, threat model, decentralized behavioral authentication protocol, and Generative Adversarial Network (GAN) design developed in this Master 2 thesis.

---

## 1. Context & Motivation

Multi-UAV systems (swarms and Flying Ad-Hoc Networks, or FANETs) cooperate across missions such as surveillance, search and rescue, precision agriculture, and environmental monitoring. Because UAVs communicate over open wireless channels in dynamic ad-hoc topologies, they are vulnerable to **identity spoofing and node hijacking attacks** (*attaques d'usurpation d'identité*), where a malicious party impersonates or takes remote control of a legitimate UAV to inject forged messages or disrupt a mission.

Conventional authentication mechanisms face practical challenges in multi-UAV ad-hoc networks:

- **Cryptographic & PKI-based schemes** (symmetric/asymmetric encryption, digital signatures, certificate authorities) introduce computational, memory, energy, and key-distribution overhead on resource-constrained aerial platforms and often depend on a central trusted authority.
- **Centralized ground-station verification** creates a single point of failure and high latency when UAVs operate autonomously in ad-hoc peer-to-peer mode.
- **Supervised intrusion detection** requires labeled examples of every possible spoofing attack, which are difficult to gather exhaustively in realistic UAV flight environments.

---

## 2. Core Contribution

To overcome these limitations, this project designs and implements a **real-time, decentralized, behavioral authentication system** for ad-hoc multi-UAV networks:

1. **Decentralized peer-to-peer verification:** Every UAV carries a lightweight trained discriminator model locally and authenticates neighboring peers directly, with no central unit required during flight.
2. **Zero cryptographic overhead at authentication time:** Identity legitimacy is evaluated from kinematic and navigational flight behavior rather than expensive signature verification.
3. **Legitimate-only training via GANs:** A Generative Adversarial Network is trained solely on automatically collected legitimate flight missions. The **Generator (`G`)** synthesizes counterfeit flight trajectories to challenge the **Discriminator (`D`)**, eliminating the need to manually record attack datasets.
4. **Two real-time modeling approaches:** The study designs, implements, and compares two GAN-based authentication paradigms:
   - **Approach 1 — Adaptive Matrix (Dense GAN):** Fixed-size sliding window of the latest `K = 24` behavioral traces.
   - **Approach 2 — Recurrent Sequence (LSTM GAN):** Variable-length growing sequence of behavioral traces with `-10` padding/masking.

---

## 3. High-Level System Architecture

The end-to-end system spans four stages, from simulated flight collection to onboard peer-to-peer authentication:

```mermaid
flowchart LR
    subgraph S1["1. Data Collection"]
        SITL["ArduPilot SITL\n(DroneKit-SITL)"]
        MAV["MAVProxy &\nMission Planner"]
        EXT["extractor.py\n(1 Hz Telemetry)"]
        SITL --> MAV --> EXT
    end

    subgraph S2["2. Preprocessing"]
        TR["Origin Translation\n(lon, lat shift)"]
        NORM["Min-Max Normalization\n[0, 1]"]
        SHAPE["Sequence Shaping\n(24x6 Matrix or Variable LSTM)"]
        TR --> NORM --> SHAPE
    end

    subgraph S3["3. Offline GAN Training"]
        Z["Latent Noise z\n(dim = 100)"]
        G["Generator (G)\nSynthetic Behavior"]
        D["Discriminator (D)\nReal (1) vs. Fake (0)"]
        Z --> G --> D
        SHAPE --> D
    end

    subgraph S4["4. Onboard Real-Time Auth"]
        UAV_A["UAV A\n(Local Discriminator D)"]
        UAV_B["UAV B\n(Local Discriminator D)"]
        UAV_A <-->|"1 Hz Behavior Traces\n(TCP / Ad-Hoc Link)"| UAV_B
    end

    EXT --> TR
    D -. "Deploy trained D (.h5)\n+ parameters.json" .-> UAV_A
    D -. "Deploy trained D (.h5)\n+ parameters.json" .-> UAV_B
```

---

## 4. Real-Time Peer-to-Peer Authentication Protocol

When two UAVs (`UAV A` and `UAV B`) establish an ad-hoc communication session, authentication is mutual and continuous throughout the flight:

1. **Initial Behavior Exchange (Bootstrap Phase):**
   - Each UAV transmits an initial sequence of its recent flight behavior traces to its peer:
     - **Adaptive Matrix approach:** `K = 24` consecutive telemetry traces (`data[3:27]`), formatted as semicolon-separated CSV rows.
     - **LSTM approach:** `12` initial consecutive telemetry traces (`data[3:15]`).
   - Upon receiving the initial batch, the verifying UAV computes the geographic translation offset `(l_lon, l_lat)` from the peer's **first trace** relative to the reference origin stored in `parameters.json`, translates every trace into the canonical region, and applies Min-Max normalization.
   - The local **Discriminator (`D`)** evaluates the normalized behavior and outputs a legitimacy probability $p \in [0, 1]$.
   - If $p > 0.5$, the peer is **authenticated** and the communication session proceeds; otherwise ($p \le 0.5$), authentication is **refused** and the connection is immediately terminated.

2. **Continuous Trace-by-Trace Verification (Operational Phase):**
   - At each communication interval (`1 s` in the simulation), both UAVs exchange their latest 6-feature telemetry trace alongside mission traffic.
   - Each receiving UAV translates and normalizes the incoming trace using the session's `(l_lon, l_lat)` offset and `parameters.json` bounds, updates its behavioral state, and re-runs `D.predict(...)`.
   - As long as $p > 0.5$, communication continues. If an attacker hijacks or spoofs a UAV and its behavioral dynamics deviate from legitimate flight patterns ($p \le 0.5$), the peer immediately rejects the node and closes the session.

```mermaid
sequenceDiagram
    participant A as UAV A (Client)
    participant B as UAV B (Server)

    A->>B: Connect (Ad-Hoc / TCP Socket)
    par Initial Handshake
        A->>B: Initial behavior batch (K=24 traces or 12 for LSTM)
        B->>A: Initial behavior batch (K=24 traces or 12 for LSTM)
    end

    Note over A,B: Translate (lon, lat) to reference origin & Min-Max normalize
    Note over A,B: Run local Discriminator D -> probability p

    alt p <= 0.5
        Note over A,B: Authentication REFUSED -> Terminate session
    else p > 0.5
        Note over A,B: Authentication VALIDATED -> Enter continuous loop
        loop Every telemetry step (1 Hz)
            A->>B: New trace t_i (6 features)
            B->>A: New trace t_i (6 features)
            Note over A,B: Shift sliding window (Adaptive Matrix) / update sequence
            Note over A,B: Evaluate p = D(behavior)
            alt p <= 0.5
                Note over A,B: Spoofing / anomaly detected -> Terminate session
            end
        end
    end
```

---

## 5. Why GANs for UAV Behavioral Authentication?

In a standard **Generative Adversarial Network (GAN)**, two neural networks compete in a minimax game:

- **Discriminator $D$** maximizes its ability to assign label `1` to real legitimate UAV flight behaviors drawn from $P_{\text{data}}$ and label `0` to synthetic counterfeit behaviors produced by $G(z)$:

$$\max_{D} \; \mathbb{E}_{x \sim P_{\text{data}}}[\log D(x)] + \mathbb{E}_{z \sim P_z}[\log(1 - D(G(z)))]$$

- **Generator $G$** transforms random Gaussian noise $z \sim \mathcal{N}(0, 1)^{100}$ into synthetic trajectories that try to fool $D$ into classifying them as legitimate (`1`):

$$\min_{G} \; \mathbb{E}_{z \sim P_z}[\log(1 - D(G(z)))] \quad \text{(implemented via maximizing } \log D(G(z)) \text{ with target label } 1\text{)}$$

As training progresses, $G$ produces increasingly plausible counterfeit flight paths, forcing $D$ to learn tight, high-precision boundaries around genuine quadcopter flight physics (altitude transitions, pitch/roll/yaw correlations, and GPS path continuity). At deployment time, $G$ is discarded and only the lightweight $D$ is installed on each UAV.

---

## 6. Comparison of the Two Approaches

| Aspect | Approach 1: Adaptive Matrix (Dense GAN) | Approach 2: Recurrent Sequence (LSTM GAN) |
| :--- | :--- | :--- |
| **Temporal Representation** | Fixed sliding window of `K = 24` consecutive traces: shape `(24, 6, 1)` | Variable-length growing prefix sequences: shape `(None, 6)` padded with `-10` |
| **Real-Time Update Rule** | FIFO shift: drop oldest trace (`matrix[1:]`), append newest trace | Append newest trace to growing history sequence |
| **Memory Footprint** | Constant `O(K)` (`24 × 6` floats per peer) | Grows linearly with mission duration (`O(T)`) |
| **Discriminator Architecture** | Multi-Layer Perceptron (Flatten + Dense + LeakyReLU + Sigmoid) | Masking + Stacked LSTM (`tanh`) + Dense + LeakyReLU + Sigmoid |
| **Observed Effectiveness** | **98.05% accuracy**, fast training (~2 h), stable convergence | **50% accuracy**, slow training (~5 h), adversarial stagnation |
| **Recommended for Deployment** | **Yes** (best model in thesis evaluation) | No (retained as experimental baseline) |
