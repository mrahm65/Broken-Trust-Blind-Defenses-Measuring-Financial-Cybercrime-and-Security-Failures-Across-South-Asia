# MFS Research Reproducibility

## Research Project
Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## Components
- Research dataset validator
- Synthetic regression tests
- GitHub Actions continuous integration

## Run Tests
Run the following command from the repository root:

    python -m unittest discover -s tests -v

## Research Baseline
- Cases: 20
- Evidence paragraphs: 282
- Mechanisms: 13
- Case-mechanism combinations: 260
- AI preliminary positives: 51
- AI preliminary uncertain decisions: 209

## Data Protection
Automated tests use synthetic data only.
Restricted evidence must not be uploaded to GitHub Actions.

## Limitations
Passing structural validation does not establish annotation accuracy.
Independent human validation remains pending.
