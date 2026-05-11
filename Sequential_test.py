from vmbpy import *

with VmbSystem.get_instance() as vmb:
    with vmb.get_camera_by_id("DEV_1AB22C021B63") as cam0:
        print(f"Cam0 opened OK - {cam0.get_name()}")

    with vmb.get_camera_by_id("DEV_1AB22C021B69") as cam1:
        print(f"Cam1 opened OK - {cam1.get_name()}")

    print("Both cameras opened successfully (sequentially)")