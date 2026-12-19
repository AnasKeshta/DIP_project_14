"""
Project 14 - Image Regression Using Linear Regression
Run:  python app.py
"""
import csv
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import numpy as np
from PIL import Image, ImageTk

import regression_core as core

NOISE_TYPES = ["gaussian", "salt_pepper", "none"]
<<<<<<< HEAD
DENOISE_METHODS = ["none", "median", "gaussian", "mean"]  # edited on main
=======
DENOISE_METHODS = ["none", "median", "gaussian", "mean", "bilateral"] # core filters
>>>>>>> 98f4a8ca3012661b72db0d436c5779959381ac80
PATCH_SIZES = ["3", "5", "7"]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Project 14 - Image Regression Using Linear Regression")
        self.resizable(False, False)
        self.gray = None          # loaded grayscale image
        self.result = None        # last pipeline result
        self.photos = {}          # keep references so images are not garbage-collected

        self._build_controls()
        self._build_display()

    # ------------------------------------------------------------------ UI
    def _build_controls(self):
        panel = ttk.Frame(self, padding=10)
        panel.grid(row=0, column=0, sticky="ns")

        # 1) image
        box = ttk.LabelFrame(panel, text="1. Image", padding=8)
        box.pack(fill="x", pady=4)
        ttk.Button(box, text="Load Image...", command=self.load_image).pack(fill="x")
        ttk.Button(box, text="Use Demo Image", command=self.use_demo).pack(fill="x", pady=(4, 0))

        # 2) noise
        box = ttk.LabelFrame(panel, text="2. Noise", padding=8)
        box.pack(fill="x", pady=4)
        self.noise_type = tk.StringVar(value="gaussian")
        ttk.Combobox(box, textvariable=self.noise_type, values=NOISE_TYPES,
                     state="readonly").pack(fill="x")
        self.noise_level = tk.DoubleVar(value=25)
        self.level_label = ttk.Label(box, text="Level: 25  (Gaussian: sigma, S&P: % pixels)",
                                     wraplength=190)
        self.level_label.pack(anchor="w", pady=(6, 0))
        ttk.Scale(box, from_=0, to=60, variable=self.noise_level,
                  command=self._on_level).pack(fill="x")

        # 3) pre-processing
        box = ttk.LabelFrame(panel, text="3. Pre-processing", padding=8)
        box.pack(fill="x", pady=4)
        ttk.Label(box, text="Noise reduction:").pack(anchor="w")
        self.denoise = tk.StringVar(value="none")
        ttk.Combobox(box, textvariable=self.denoise, values=DENOISE_METHODS,
                     state="readonly").pack(fill="x")
        self.use_he = tk.BooleanVar(value=False)
        ttk.Checkbutton(box, text="Histogram Equalization",
                        variable=self.use_he).pack(anchor="w", pady=(6, 0))

        # 4) regression
        box = ttk.LabelFrame(panel, text="4. Linear Regression", padding=8)
        box.pack(fill="x", pady=4)
        ttk.Label(box, text="Patch size (k x k):").pack(anchor="w")
        self.patch = tk.StringVar(value="3")
        ttk.Combobox(box, textvariable=self.patch, values=PATCH_SIZES,
                     state="readonly").pack(fill="x")

        # 5) actions
        box = ttk.LabelFrame(panel, text="5. Run", padding=8)
        box.pack(fill="x", pady=4)
        ttk.Button(box, text="Run Regression", command=self.run_regression).pack(fill="x")
        ttk.Button(box, text="Run Comparison", command=self.run_comparison).pack(fill="x", pady=4)
        ttk.Button(box, text="Save Results...", command=self.save_results).pack(fill="x")

    def _build_display(self):
        grid = ttk.Frame(self, padding=10)
        grid.grid(row=0, column=1)
        titles = ["Reference (target)", "Noisy input", "Input to model",
                  "Predicted image", "Error map"]
        self.image_labels = {}
        keys = ["reference", "noisy", "model_input", "predicted", "error_map"]
        for i, (key, title) in enumerate(zip(keys, titles)):
            cell = ttk.Frame(grid)
            cell.grid(row=i // 3, column=i % 3, padx=6, pady=6)
            ttk.Label(cell, text=title, font=("Segoe UI", 10, "bold")).pack()
            lbl = tk.Label(cell, width=36, height=17, bg="#dddddd")
            lbl.pack()
            self.image_labels[key] = lbl

        cell = ttk.Frame(grid)
        cell.grid(row=1, column=2, padx=6, pady=6)
        ttk.Label(cell, text="Results", font=("Segoe UI", 10, "bold")).pack()
        self.text = tk.Text(cell, width=34, height=17, font=("Consolas", 9), wrap="word")
        self.text.pack()
        self._set_text("Load an image (or use the demo image),\nthen press 'Run Regression'.")

    # ------------------------------------------------------------ helpers
    def _on_level(self, _=None):
        self.level_label.config(
            text=f"Level: {int(self.noise_level.get())}  (Gaussian: sigma, S&P: % pixels)")

    def _set_text(self, s):
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("end", s)
        self.text.config(state="disabled")

    def _show(self, key, arr):
        photo = ImageTk.PhotoImage(Image.fromarray(arr))
        self.photos[key] = photo
        self.image_labels[key].config(image=photo, width=arr.shape[1], height=arr.shape[0])

    def _params(self):
        return dict(noise_kind=self.noise_type.get(),
                    noise_level=int(self.noise_level.get()),
                    use_he=self.use_he.get())

    def _need_image(self):
        if self.gray is None:
            messagebox.showwarning("No image", "Please load an image first.")
            return False
        return True

    # ------------------------------------------------------------ actions
    def load_image(self):
        path = filedialog.askopenfilename(
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff"), ("All", "*.*")])
        if not path:
            return
        try:
            self.gray = core.load_gray(path)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self._show("reference", self.gray)
        self._set_text(f"Loaded: {os.path.basename(path)}\nSize: {self.gray.shape[1]}x{self.gray.shape[0]}")

    def use_demo(self):
        self.gray = core.make_demo_image()
        self._show("reference", self.gray)
        self._set_text("Demo image loaded.\nPress 'Run Regression'.")

    def run_regression(self):
        if not self._need_image():
            return
        k = int(self.patch.get())
        self.config(cursor="watch")
        self.update_idletasks()
        try:
            r = core.run_pipeline(self.gray, denoise=self.denoise.get(), patch=k,
                                  **self._params())
        finally:
            self.config(cursor="")
        self.result = r
        for key in ("reference", "noisy", "model_input", "predicted", "error_map"):
            self._show(key, r[key])

        noisy_rmse = core.rmse(r["reference"], r["noisy"])
        kernel = np.array2string(r["kernel"], precision=2, suppress_small=True)
        self._set_text(
            f"Patch: {k}x{k}   Pre-filter: {self.denoise.get()}\n"
            f"HE: {'on' if self.use_he.get() else 'off'}\n\n"
            f"Noisy input   RMSE: {noisy_rmse:.2f}\n"
            f"Prediction    MSE : {r['mse']:.2f}\n"
            f"Prediction    RMSE: {r['rmse']:.2f}\n"
            f"Held-out px   RMSE: {r['test_rmse']:.2f}\n\n"
            f"Learned weights:\n{kernel}\n"
            f"Intercept: {r['intercept']:.2f}")

    def run_comparison(self):
        if not self._need_image():
            return
        self.config(cursor="watch")
        self.update_idletasks()
        try:
            rows = core.run_comparison(self.gray, **self._params())
        finally:
            self.config(cursor="")
        ComparisonWindow(self, rows)

    def save_results(self):
        if self.result is None:
            messagebox.showwarning("Nothing to save", "Run the regression first.")
            return
        folder = filedialog.askdirectory(title="Choose a folder for the results")
        if not folder:
            return
        for key in ("reference", "noisy", "model_input", "predicted", "error_map"):
            core.save_gray(os.path.join(folder, f"{key}.png"), self.result[key])
        r = self.result
        with open(os.path.join(folder, "metrics.txt"), "w", encoding="utf-8") as f:
            f.write(f"MSE  = {r['mse']:.4f}\nRMSE = {r['rmse']:.4f}\n"
                    f"Held-out MSE  = {r['test_mse']:.4f}\nHeld-out RMSE = {r['test_rmse']:.4f}\n"
                    f"Weights:\n{r['kernel']}\nIntercept = {r['intercept']:.4f}\n")
        messagebox.showinfo("Saved", f"Results saved in:\n{folder}")


class ComparisonWindow(tk.Toplevel):
    def __init__(self, parent, rows):
        super().__init__(parent)
        self.title("Comparison - MSE / RMSE")
        self.resizable(False, False)
        self.rows = rows

        table = ttk.Treeview(self, columns=("method", "mse", "rmse"), show="headings", height=len(rows))
        for col, text, w in (("method", "Method", 300), ("mse", "MSE", 90), ("rmse", "RMSE", 90)):
            table.heading(col, text=text)
            table.column(col, width=w, anchor="w" if col == "method" else "e")
        for r in rows:
            table.insert("", "end", values=(r["method"], f"{r['mse']:.2f}", f"{r['rmse']:.2f}"))
        table.pack(padx=10, pady=(10, 4))
        ttk.Button(self, text="Save CSV...", command=self.save).pack(pady=(4, 10))

    def save(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="comparison.csv",
                                            filetypes=[("CSV", "*.csv")])
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["method", "mse", "rmse"])
            for r in self.rows:
                w.writerow([r["method"], f"{r['mse']:.4f}", f"{r['rmse']:.4f}"])
        messagebox.showinfo("Saved", "CSV saved.", parent=self)


if __name__ == "__main__":
    App().mainloop()
