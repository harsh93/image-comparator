## Local Image Deduplication CLI

Offline, CLI-based image deduplication tool that scans directories recursively, computes perceptual hashes (pHash, dHash), validates near-duplicates via SSIM, and produces deterministic duplicate clusters with safe deletion options.

### Features

- Recursive directory scanning
- Image normalization (size, color-space)
- Perceptual hashing (pHash primary, dHash secondary)
- SSIM-based validation for near-duplicates
- Deterministic duplicate clustering
- Safe deletion with dry-run, trash/quarantine, and rollback manifest
- JSON and CSV reports
- YAML configuration, structured logging, multiprocessing

### Quick Start

```bash
pip install -e .

image-dedup --config config/example.yaml
```

# image-comparator