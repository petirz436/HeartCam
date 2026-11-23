"""HeartCam Step 1-4 demo: webcam/video ROI tracking, Green rPPG, Bandpass+FFT BPM, and plots."""

import argparse
from collections import deque
from pathlib import Path
import time
from typing import Optional

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.face_roi import FaceROIDetector
from src.rppg_methods import extract_rppg_signal
from src.signal_processing import process_rppg_signal


def save_analysis_plots(
    result: dict,
    fps: float,
    output_dir: Path,
    prefix: str = "rppg_green",
) -> Path:
    """Save raw vs filtered rPPG signal and FFT power spectrum as PNG."""
    output_dir.mkdir(parents=True, exist_ok=True)
    plot_path = output_dir / f"{prefix}_analysis.png"

    raw = result["raw"]
    filtered = result["filtered"]
    freqs = result["freqs"]
    power = result["power"]
    bpm = float(result["bpm"])

    t = np.arange(len(raw)) / fps

    fig, axes = plt.subplots(2, 1, figsize=(10, 6), constrained_layout=True)

    axes[0].plot(t, raw - np.mean(raw), color="#94a3b8", alpha=0.8, label="Raw Green (zero-mean)")
    axes[0].plot(t, filtered, color="#16a34a", linewidth=1.6, label="Bandpass Filtered (0.7–4.0 Hz)")
    axes[0].set_title(f"HeartCam rPPG Signal (Green) — Estimated HR: {bpm:.1f} BPM")
    axes[0].set_xlabel("Time (s)")
    axes[0].set_ylabel("Amplitude")
    axes[0].legend(loc="upper right")
    axes[0].grid(True, alpha=0.3)

    mask = (freqs >= 0.5) & (freqs <= 4.5)
    if np.any(mask):
        bpm_axis = freqs[mask] * 60.0
        axes[1].plot(bpm_axis, power[mask], color="#2563eb", linewidth=1.6)
        if bpm > 0:
            axes[1].axvline(bpm, color="#dc2626", linestyle="--", label=f"Peak: {bpm:.1f} BPM")
            axes[1].legend(loc="upper right")
    axes[1].set_title("FFT Power Spectrum")
    axes[1].set_xlabel("Heart Rate (BPM)")
    axes[1].set_ylabel("Power")
    axes[1].grid(True, alpha=0.3)

    fig.savefig(plot_path, dpi=150)
    plt.close(fig)
    return plot_path


def run_demo(
    source: str = "0",
    window_sec: float = 10.0,
    max_duration: Optional[float] = None,
    output_dir: Path = Path("outputs"),
    no_display: bool = False,
) -> None:
    """Run HeartCam rPPG demo on webcam index or video file."""
    cap_source: int | str = int(source) if source.isdigit() else source
    cap = cv2.VideoCapture(cap_source)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video source: {source}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 1.0 or fps > 120.0:
        fps = 30.0

    detector = FaceROIDetector()
    max_samples = max(30, int(window_sec * fps))
    min_samples = max(30, int(4.0 * fps))
    rgb_buffer: deque[np.ndarray] = deque(maxlen=max_samples)

    last_result: Optional[dict] = None
    last_snapshot: Optional[np.ndarray] = None
    start_time = time.time()

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            face_box = detector.detect_face(frame)
            roi_boxes = detector.get_roi_boxes(face_box) if face_box else None

            if roi_boxes is not None:
                rgb_mean = detector.extract_rgb_mean(frame, roi_boxes)
                if rgb_mean is not None:
                    rgb_buffer.append(rgb_mean)

            if len(rgb_buffer) >= min_samples:
                green_sig = extract_rppg_signal(np.array(rgb_buffer), method="green")
                last_result = process_rppg_signal(green_sig, fps=fps)

            display = detector.draw_overlays(frame.copy(), face_box, roi_boxes)
            bpm_text = (
                f"BPM (Green): {last_result['bpm']:.1f}"
                if last_result is not None
                else f"Collecting signal... ({len(rgb_buffer)}/{min_samples})"
            )
            cv2.putText(
                display,
                bpm_text,
                (16, 36),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 255),
                2,
                cv2.LINE_AA,
            )
            last_snapshot = display

            if not no_display:
                cv2.imshow("HeartCam - rPPG (Green Baseline)", display)
                key = cv2.waitKey(1) & 0xFF
                if key == ord("q"):
                    break
                if key == ord("s") and last_result is not None:
                    output_dir.mkdir(parents=True, exist_ok=True)
                    cv2.imwrite(str(output_dir / "roi_snapshot.png"), display)
                    plot_path = save_analysis_plots(last_result, fps, output_dir)
                    print(f"Saved snapshot and plot to {plot_path}")

            if max_duration is not None and (time.time() - start_time) >= max_duration:
                break
    finally:
        cap.release()
        if not no_display:
            cv2.destroyAllWindows()

    if last_result is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        if last_snapshot is not None:
            cv2.imwrite(str(output_dir / "roi_snapshot.png"), last_snapshot)
        plot_path = save_analysis_plots(last_result, fps, output_dir)
        print(f"Estimated BPM (Green): {last_result['bpm']:.1f}")
        print(f"Saved analysis plot: {plot_path}")
    else:
        print("Not enough face frames collected to estimate BPM.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="HeartCam rPPG Demo (Step 1-4)")
    parser.add_argument(
        "--source",
        default="0",
        help="Webcam index (e.g. 0) or path to video file",
    )
    parser.add_argument(
        "--window",
        type=float,
        default=10.0,
        help="Sliding window length in seconds (default: 10.0)",
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=None,
        help="Optional max capture duration in seconds",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs"),
        help="Directory to save snapshot and matplotlib plots",
    )
    parser.add_argument(
        "--no-display",
        action="store_true",
        help="Run without OpenCV GUI window",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_demo(
        source=args.source,
        window_sec=args.window,
        max_duration=args.duration,
        output_dir=args.output_dir,
        no_display=args.no_display,
    )

