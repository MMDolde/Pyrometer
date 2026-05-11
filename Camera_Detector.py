from vmbpy import *

with VmbSystem.get_instance() as vmb:
    cameras = vmb.get_all_cameras()

    if not cameras:
        print("No cameras found!")
    else:
        print(f"Found {len(cameras)} camera(s):")
        for cam in cameras:
            print(f"  - {cam.get_name()} | ID: {cam.get_id()} | Model: {cam.get_model()}")