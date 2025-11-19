import cv2
import os

def main():

    CAM_INDEX = 0
    FRAME_WIDTH = 3840
    API_PREF = cv2.CAP_ANY
    FRAME_HEIGHT = 2160
    FPS = 30

    OUTPUT_FILENAME = "capture.png"
    OUTPUT_PATH = os.path.abspath(OUTPUT_FILENAME)
    # -------------------

    cap = cv2.VideoCapture(CAM_INDEX, API_PREF)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open camera at index {CAM_INDEX}")

    # Request 4K
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, FPS)

    print("[INFO] Camera opened. Preview window active.")
    print("[INFO] Press 'c' to capture ONE image and close.")
    print("[INFO] Press 'q' to quit without saving.")

    cv2.namedWindow("Preview", cv2.WINDOW_NORMAL)

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[ERROR] Failed to read frame.")
            break

        cv2.imshow("Preview", frame)
        key = cv2.waitKey(1) & 0xFF

        if key == ord('c'):
            cv2.imwrite(OUTPUT_PATH, frame)
            print(f"[SAVED] Image saved:")
            print(f"        {OUTPUT_PATH}")
            break  # exit right after capture

        elif key == ord('q'):
            print("[INFO] Quit without saving.")
            break

    cap.release()
    cv2.destroyAllWindows()
    print("[INFO] Camera closed. Window closed.")


if __name__ == "__main__":
    main()
