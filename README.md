# EHS-Net: Equivariant Harmonic Spectral Networks for Cryo-ET

**Repository for Object Identification in Cryo-Electron Tomography.**

## Dataset
The full dataset (9GB+) is excluded from this repository. 
A **small validation subset** (JSON annotations and metadata) is provided in the `dataset_preview/` directory for reference.

## Structure
- `RES/`: Figures and result metrics (ROC curves, Confusion Matrices).
- `Checkpoint/`: Saved model weights.
- `main8.py`: Core training logic.
- `dataset_preview/`: Lightweight validation picks (no heavy voxel data).
