# Project 14 - Image Regression Using Linear Regression

Suez Canal University - Faculty of Computers and Informatics - Image Processing 2026-2027

## Overview (in 30 seconds)
A noisy image has wrong pixel values. We **rebuild a clean image from a noisy one using Linear Regression**,
then measure how close the result is to the original.

**Idea:** every pixel is predicted from its neighbours (a k x k patch):

    pixel = w1*p1 + w2*p2 + ... + wn*pn + b

Linear Regression learns the weights from the image. Noise is random, so the neighbours together
give a better guess than the single noisy pixel.

## How it works
1. **Original image** (optionally Histogram Equalization for better contrast)
2. **Add noise** (Gaussian or Salt & Pepper), optional noise reduction (median / gaussian / mean / bilateral)
3. **Linear Regression** on k x k patches (k = 3, 5, 7); trained on 70% of the pixels, predicts all pixels
4. **Error analysis**: MSE, RMSE, PSNR (dB), error map, held-out RMSE (30% of pixels not used for training)

## Run
    pip install -r requirements.txt
    python app.py

Buttons: **Run Regression** (one experiment), **Run Comparison** (8-method table, can be saved as CSV),
**Save Results** (images + metrics.txt).

## Files
| File | Purpose |
|---|---|
| `regression_core.py` | All the logic, marked `[PART 1]` ... `[PART 5]` |
| `app.py` | Tkinter GUI (not a team part) |
| `requirements.txt` | numpy, opencv-python, scikit-learn, pillow |

## Team parts (5 students)
| # | Part | Code |
|---|---|---|
| 1 | Image I/O + Histogram Equalization | `load_gray`, `save_gray`, `make_demo_image`, `equalize` |
| 2 | Noise + Noise Reduction | `add_noise`, `reduce_noise` |
| 3 | Regression Engine | `extract_patches`, `fit_predict` |
| 4 | Evaluation + Error Analysis | `split_pixels`, `mse`, `rmse`, `psnr`, `make_error_map` |
| 5 | Comparison + Report | `run_comparison` |

`run_pipeline` connects parts 1-4 (its lines are marked); everyone should read it.

## Note for the report
MSE/RMSE/PSNR are computed against the *reference*. When Histogram Equalization is on, the reference is the
equalized image, so compare numbers only between runs with the same HE setting.

## Recent Updates
- **PR #1 (`feature/bilateral-filter`):** Added an edge-preserving **bilateral filter** option for noise reduction via OpenCV (`cv2.bilateralFilter`).
- **PR #2 (`feature/psnr-metric`):** Added the **PSNR** (Peak Signal-to-Noise Ratio, in dB) image quality metric to the pipeline and GUI.
- **Merge conflict resolution (`c5d307d`):** Resolved a merge conflict in `app.py` while integrating changes onto `main`.
