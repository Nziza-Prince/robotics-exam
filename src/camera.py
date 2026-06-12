import cv2

def add_camera_arg(parser):
    parser.add_argument(
        "--camera",
        default="0",
        help="Camera index or video path. Use 0, 1, 2... for USB cameras.",
    )


def open_camera(camera="0", strict=False):
    try:
        cam = int(camera)
    except (TypeError, ValueError):
        cam = camera

    cap = cv2.VideoCapture(cam)
    if cap.isOpened():
        return cap

    cap.release()
    if strict:
        raise RuntimeError(f"Camera not opened: {camera}. Try --camera 0, 1, or 2.")
    return cap
def main():
    cap = cv2.VideoCapture(1)
    if not cap.isOpened():
        raise RuntimeError("Camera not opened. Try changing index (0/1/2).")
    
    print("Camera test. Press 'q' to quit.")
    
    while True:
        ok, frame = cap.read()
        if not ok:
            print("Failed to read frame.")
            break
        
        cv2.imshow("Camera Test", frame)
        if (cv2.waitKey(1) & 0xFF) == ord("q"):
            break
    
    cap.release()
    cv2.destroyAllWindows()
if __name__ == "__main__":
    main()
