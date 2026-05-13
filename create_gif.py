import numpy as np
import imageio as iio
import cv2
import os

def create_gifs(save_dir, num_cameras, fps=10, resize=None):
    """
    This function creates a GIF file of the desired capture.

    Args:
        save_dir (str): Location where the camera directories are saved to
        num_cameras (int): Number of cameras used during capture
        fps (float): Frames per second to calculate timestamp
        resize (float): Resizing factor to make the gif smaller

    Returns:
        file: Saves a .gif file
    """
    print("\nGenerating GIFs...")

    for cam_idx in range(num_cameras):
        preview_dir = os.path.join(save_dir, f"cam{cam_idx}", "preview")
        print(f"  Writing from {preview_dir}")
        gif_path = os.path.join(save_dir, f"cam{cam_idx}_preview.gif")

        files = sorted([f for f in os.listdir(preview_dir) if f.endswith(".png")])

        if not files:
            print(f"  Warning: No frames found for Cam {cam_idx}")
            continue
        
        with iio.get_writer(gif_path, mode="I", fps=fps, loop=0) as writer:
            for i, filename in enumerate(files):
                file_path = os.path.join(preview_dir, filename)
                print(f"  Writing file {filename} to GIF")

                frame = cv2.imread(file_path)
                if frame is None:
                    continue

                timestamp = f"Frame: {i} | Time: {i/fps:.2f}s"
                cv2.putText(
                    frame,
                    timestamp,
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.0,
                    (255, 255, 255),
                    2,
                    cv2.LINE_AA,
                )

                if resize is not None:
                    frame = cv2.resize(frame, (0, 0), fx=resize, fy=resize)

                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                writer.append_data(frame_rgb)

CAMERA_IDS = [
    "DEV_1AB22C021B63",
    "DEV_1AB22C021B69",
]
NUM_FRAMES = 10
SAVE_DIR = "captures"

create_gifs(SAVE_DIR, len(CAMERA_IDS), fps=10, resize=0.5)