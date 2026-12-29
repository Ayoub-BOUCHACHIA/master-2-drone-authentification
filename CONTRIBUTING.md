# Contributing to Machine Learning for UAV Network Authentication

Thank you for your interest in contributing to this Master 2 research project! Whether you are improving documentation, adding cross-platform compatibility, reproducing experiments, or exploring new UAV authentication architectures, your contributions are welcome.

---

## Important Note on Preserving Thesis Artifacts

This repository archives the original Master 2 final-year thesis (PFE) defended at USTHB in September 2021, including the original manuscript (`mémoire.pdf`), defense slides (`présentation.pptx`), datasets, trained checkpoints, and experimental scripts.

- **Do not overwrite or alter** the original thesis PDF/PPTX files or raw collected datasets (`data/legitimate/`).
- If you propose code modernization (such as cross-platform `os.path.join` fixes, Python 3.10+ / TensorFlow 2.x compatibility updates, or new model architectures), clearly describe how your changes relate to the original thesis baseline in your Pull Request.

---

## Ways to Contribute

- **Documentation:** Clarify setup instructions, fix typos, expand architecture explanations, or add usage examples in `docs/`.
- **Reproducibility & Portability:** Add `requirements.txt`, cross-platform path handling, or Docker/Colab reproducibility guides (without breaking existing workflows).
- **Research Extensions:** Experiment with the future perspectives outlined in the thesis — e.g., incorporating velocity/timing behavioral features, WGAN-GP/GRU/Transformer sequence discriminators, or hybrid ML + lightweight cryptography.
- **Bug Reports & Questions:** Open an issue detailing the environment, steps to reproduce, and observed behavior.

---

## Getting Started

1. **Fork the repository** on GitHub.
2. **Clone your fork** with Git LFS enabled:

   ```bash
   git lfs install
   git clone https://github.com/<your-username>/master-2-drone-authentification.git
   cd master-2-drone-authentification
   git lfs pull
   ```

3. **Create a feature branch** from `master`:

   ```bash
   git checkout -b docs/improve-simulation-guide
   ```

   Suggested branch prefixes:
   - `docs/` — Documentation improvements
   - `fix/` — Bug fixes or portability fixes
   - `feat/` — New experiments, architectures, or tooling
   - `refactor/` — Code cleanup without changing behavior

---

## Pull Request Guidelines

1. **Keep changes focused:** Submit one logical change per Pull Request.
2. **Update documentation:** If your change modifies script usage, parameters, or dependencies, update the relevant files in `docs/` and `README.md`.
3. **Avoid committing temporary or large untracked binaries:** Do not commit `__pycache__/`, `.ipynb_checkpoints/`, local IDE configs, or large datasets/weights unless tracked appropriately via Git LFS and discussed in an issue first.
4. **Fill out the PR template:** Complete all sections of [`.github/pull_request_template.md`](.github/pull_request_template.md) so maintainers can review your contribution efficiently.
5. **Verify your changes:**
   - Test modified scripts/notebooks in a clean environment when applicable.
   - Check that all Markdown links and code blocks render cleanly.

---

## Code & Documentation Style

- **Documentation language:** Write documentation in clear, concise **English** (referencing original French directory or thesis names verbatim where needed).
- **Python style:** Follow [PEP 8](https://peps.python.org/pep-0008/) for new Python code and prefer `pathlib` or `os.path.join` for cross-platform paths.
- **Commit messages:** Use clear, descriptive imperative messages (e.g., `docs: add Adaptive Matrix preprocessing details` or `fix: use cross-platform paths in ModelAdapt`).

---

## License

By contributing to this repository, you agree that your contributions will be licensed under the project's [MIT License](LICENSE).
