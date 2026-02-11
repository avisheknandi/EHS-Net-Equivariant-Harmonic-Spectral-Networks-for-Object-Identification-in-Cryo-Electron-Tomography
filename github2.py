import os
import shutil
import subprocess

# --- Configuration ---
REPO_URL = "https://github.com/avisheknandi/EHS-Net-Equivariant-Harmonic-Spectral-Networks-for-Object-Identification-in-Cryo-Electron-Tomography.git"
FULL_DATA_DIR = "czii_data"
SUBSET_DIR = "dataset_preview"

def run_git(cmd):
    print(f"Running: {cmd}")
    try:
        subprocess.run(cmd, shell=True, check=True)
    except subprocess.CalledProcessError:
        print(f"Warning: Command '{cmd}' encountered an issue (e.g., remote exists). Continuing...")

def main():
    cwd = os.getcwd()
    
    # 1. Create .gitignore (Exclude 9GB data and large checkpoints)
    print("Creating .gitignore...")
    with open(".gitignore", "w") as f:
        f.write(f"""
# Exclude full dataset
{FULL_DATA_DIR}/
*.zarr
*.mrc

# Exclude large checkpoints (>100MB) but keep specific ones if needed
*.pth
!ehsnet_sota_checkpoint.pth

# System
__pycache__/
.DS_Store
.idea/
.vscode/
""")

    # 2. Create README.md
    print("Creating README.md...")
    with open("README.md", "w") as f:
        f.write(f"""# EHS-Net: Equivariant Harmonic Spectral Networks for Cryo-ET

**Repository for Object Identification in Cryo-Electron Tomography.**

## Dataset
The full dataset (9GB+) is excluded from this repository. 
A **small validation subset** (JSON annotations and metadata) is provided in the `{SUBSET_DIR}/` directory for reference.

## Structure
- `RES/`: Figures and result metrics (ROC curves, Confusion Matrices).
- `Checkpoint/`: Saved model weights.
- `main8.py`: Core training logic.
- `dataset_preview/`: Lightweight validation picks (no heavy voxel data).
""")

    # 3. Create Small Validation Subset (JSONs only, no Zarr)
    print("Preparing validation subset...")
    if os.path.exists(SUBSET_DIR):
        shutil.rmtree(SUBSET_DIR)
    
    # Structure based on your logs: czii_data/train/overlay/ExperimentRuns/TS_5_4/Picks/*.json
    # We copy only the Picks folder from one experiment (TS_5_4)
    src_picks = os.path.join(cwd, FULL_DATA_DIR, "train", "overlay", "ExperimentRuns", "TS_5_4", "Picks")
    dst_picks = os.path.join(cwd, SUBSET_DIR, "train", "overlay", "ExperimentRuns", "TS_5_4", "Picks")
    
    try:
        if os.path.exists(src_picks):
            shutil.copytree(src_picks, dst_picks)
            print(f"-> Copied validation annotations from {src_picks}")
        else:
            print("-> Warning: Specific experiment path not found. Creating empty subset folder.")
            os.makedirs(SUBSET_DIR, exist_ok=True)
            
        # Also copy the sample csv if it exists
        if os.path.exists("sample_submission.csv"):
            shutil.copy("sample_submission.csv", os.path.join(SUBSET_DIR, "sample_submission.csv"))
            
    except Exception as e:
        print(f"Error creating subset: {e}")

    # 4. Git Operations
    print("Initializing and pushing to Git...")
    commands = [
        "git init",
        "git add .",
        "git commit -m 'Initial commit: EHS-Net code with validation subset'",
        "git branch -M main",
        f"git remote add origin {REPO_URL}",
        f"git remote set-url origin {REPO_URL}", # Ensure URL is set even if remote exists
        "git push -u origin main"
    ]

    for cmd in commands:
        run_git(cmd)

    print("\nDone! Code and subset pushed.")

if __name__ == "__main__":
    main()