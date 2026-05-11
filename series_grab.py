from vmbpy import *
import cv2
import numpy as np
import time
import os

CAMERA_ID = "DEV_1AB22C021B63"  # your actual camera ID
NUM_FRAMES = 10
SAVE_DIR = "captures"

os.makedirs(SAVE_DIR, exist_ok=True)
os.makedirs(os.path.join(SAVE_DIR, "raw"), exist_ok=True)
os.makedirs(os.path.join(SAVE_DIR, "preview"), exist_ok=True)

frame_count = 0


class Handler:
    def __call__(self, cam: Camera, stream: Stream, frame: Frame):
        global frame_count

        if frame.get_status() == FrameStatus.Complete:
            img = frame.as_numpy_ndarray()
            print(f"Frame {frame_count} - min: {img.min()} max: {img.max()} mean: {img.mean():.1f}")

            # Save raw 12-bit data as 16-bit PNG (12-bit fits inside 16-bit fine)
            raw_filename = os.path.join(SAVE_DIR, "raw", f"frame_{frame_count:04d}_raw.png")
            cv2.imwrite(raw_filename, img.astype(np.uint16))

            # Save 8-bit preview for quick viewing
            img_8bit = (img / 4095.0 * 255).astype(np.uint8)
            preview_filename = os.path.join(SAVE_DIR, "preview", f"frame_{frame_count:04d}_preview.png")
            cv2.imwrite(preview_filename, img_8bit)

            print(f"Saved raw and preview for frame {frame_count}")
            frame_count += 1
        else:
            print(f"Frame {frame_count} incomplete - status: {frame.get_status()}")

        cam.queue_frame(frame)


with VmbSystem.get_instance() as vmb:
    with vmb.get_camera_by_id(CAMERA_ID) as cam:

        cam.TriggerSelector.set("FrameStart")
        cam.TriggerMode.set("On")
        cam.TriggerSource.set("Software")
        cam.TriggerActivation.set("RisingEdge")
        cam.AcquisitionMode.set("Continuous")
        cam.ExposureAuto.set("Off")
        cam.ExposureTime.set(5000)

        handler = Handler()

        try:
            cam.start_streaming(handler=handler, buffer_count=10)
            print("Waiting for camera to be ready...")
            time.sleep(0.5)

            print(f"Capturing {NUM_FRAMES} frames...")
            start_time = time.time()

            for i in range(NUM_FRAMES):
                cam.TriggerSoftware.run()
                time.sleep(0.05)

            time.sleep(1)

            elapsed = time.time() - start_time
            print(f"\nDone! Captured {frame_count} frames in {elapsed:.2f} seconds")
            print(f"Effective rate: {frame_count / elapsed:.1f} fps")

        finally:
            cam.stop_streaming()