from vmbpy import *
import cv2

CAMERA_ID = "DEV_1AB22C021B63"  # replace with your actual camera ID


class Handler:
    def __call__(self, cam: Camera, stream: Stream, frame: Frame):
        if frame.get_status() == FrameStatus.Complete:
            print("Frame captured successfully!")

            # Convert to BGR for OpenCV saving
            if frame.get_pixel_format() != PixelFormat.Mono8:
                converted = frame.convert_pixel_format(PixelFormat.Mono8)
            else:
                converted = frame

            img = converted.as_numpy_ndarray()
            cv2.imwrite("test_frame.png", img)
            print("Saved as test_frame.png")
        else:
            print("Frame incomplete or failed")

        cam.queue_frame(frame)


with VmbSystem.get_instance() as vmb:
    with vmb.get_camera_by_id(CAMERA_ID) as cam:

        cam.TriggerSelector.set("FrameStart")
        cam.TriggerMode.set("On")
        cam.TriggerSource.set("Software")
        cam.TriggerActivation.set("RisingEdge")
        cam.AcquisitionMode.set("Continuous")
        cam.ExposureAuto.set("Off")  # take manual control
        cam.ExposureTime.set(10000)  # value is in microseconds, so this = 10ms
        cam.Gain.set(0)  # 0 = no gain, increase if image is too dark
        cam.set_pixel_format(PixelFormat.Mono12)

        handler = Handler()

        try:
            cam.start_streaming(handler=handler, buffer_count=10)
            print("Streaming started, firing software trigger...")

            cam.TriggerSoftware.run()

            import time

            time.sleep(2)  # wait for frame

        finally:
            cam.stop_streaming()