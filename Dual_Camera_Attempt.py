from vmbpy import *
import cv2
import numpy as np
import time
import os
import threading

# --- Configuration ---
CAMERA_IDS = [
    "DEV_1AB22C021B63",   # Camera 450nm - replace with your actual IDs
    "DEV_1AB22C021B69",   # Camera 900nm - replace with your actual IDs
]
NUM_FRAMES = 10
SAVE_DIR = "captures"

# Create output directories for each camera
for cam_idx in range(len(CAMERA_IDS)):
    os.makedirs(os.path.join(SAVE_DIR, f"cam{cam_idx}", "raw"), exist_ok=True)
    os.makedirs(os.path.join(SAVE_DIR, f"cam{cam_idx}", "preview"), exist_ok=True)


class Handler:
    """Frame handler for a single camera. Each camera gets its own instance."""

    def __init__(self, cam_index: int):
        self.cam_index = cam_index
        self.frame_count = 0
        self.lock = threading.Lock()

    def __call__(self, cam: Camera, stream: Stream, frame: Frame):
        if frame.get_status() == FrameStatus.Complete:
            img = frame.as_numpy_ndarray()

            with self.lock:
                count = self.frame_count
                self.frame_count += 1

            print(f"[Cam {self.cam_index}] Frame {count} - "
                  f"min: {img.min()} max: {img.max()} mean: {img.mean():.1f}")

            # Save raw 16-bit PNG (12-bit data fits inside 16-bit fine)
            raw_path = os.path.join(SAVE_DIR, f"cam{self.cam_index}", "raw",
                                    f"frame_{count:04d}_raw.png")
            cv2.imwrite(raw_path, img.astype(np.uint16))

            # Save 8-bit preview for quick viewing
            img_8bit = (img / 4095.0 * 255).astype(np.uint8)
            preview_path = os.path.join(SAVE_DIR, f"cam{self.cam_index}", "preview",
                                        f"frame_{count:04d}_preview.png")
            cv2.imwrite(preview_path, img_8bit)

            print(f"[Cam {self.cam_index}] Saved frame {count}")
        else:
            print(f"[Cam {self.cam_index}] Incomplete frame - status: {frame.get_status()}")

        cam.queue_frame(frame)


def setup_camera(cam: Camera):
    cam.TriggerSelector.set("FrameStart")
    cam.TriggerMode.set("On")
    cam.TriggerSource.set("Software")
    cam.TriggerActivation.set("RisingEdge")
    cam.AcquisitionMode.set("Continuous")
    cam.ExposureAuto.set("Off")
    cam.ExposureTime.set(5000)
    cam.set_pixel_format(PixelFormat.Mono12)  # add this line


def trigger_loop(cameras: list, num_frames: int):
    """Fire software triggers on all cameras simultaneously using threads."""
    def trigger_all():
        for cam in cameras:
            cam.TriggerSoftware.run()

    print(f"Capturing {num_frames} frames on {len(cameras)} cameras...")
    start_time = time.time()

    for i in range(num_frames):
        # Run triggers in parallel so both cameras fire at the same time
        threads = [threading.Thread(target=lambda c=cam: c.TriggerSoftware.run())
                   for cam in cameras]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        time.sleep(0.1) #setting the recording fps 0.1 is 10fpt 0.05 20fps ect.

    return start_time


with VmbSystem.get_instance() as vmb:
    # Open all cameras
    cam_objects = [vmb.get_camera_by_id(cid) for cid in CAMERA_IDS]
    handlers = [Handler(i) for i in range(len(CAMERA_IDS))]

    # Use nested context managers to keep all cameras open simultaneously
    def run_capture(cam_list, handler_list, depth=0):
        if depth == len(cam_list):
            # All cameras are open — set up and stream
            for cam, handler in zip(cam_list, handler_list):
                setup_camera(cam)
                cam.start_streaming(handler=handler, buffer_count=10)

            print("Waiting for cameras to be ready...")
            time.sleep(0.5)

            try:
                start_time = trigger_loop(cam_list, NUM_FRAMES)
                time.sleep(1)  # Allow last frames to arrive

                elapsed = time.time() - start_time
                total_frames = sum(h.frame_count for h in handler_list)
                print(f"\nDone! Captured frames in {elapsed:.2f} seconds")
                for i, h in enumerate(handler_list):
                    print(f"  Cam {i}: {h.frame_count} frames "
                          f"({h.frame_count / elapsed:.1f} fps)")
            finally:
                for cam in cam_list:
                    cam.stop_streaming()
        else:
            with cam_list[depth]:
                run_capture(cam_list, handler_list, depth + 1)

    run_capture(cam_objects, handlers)