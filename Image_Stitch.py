import os
import cv2
from datetime import datetime


def init_camera(cam_index: int = 0,
                frame_width: int = 3840,
                frame_height: int = 2160,
                fps: int = 30) -> cv2.VideoCapture:
    """
    Initialize the Mokose 4K camera on Windows.
    """
    cap = cv2.VideoCapture(cam_index, cv2.CAP_DSHOW)  # CAP_DSHOW is often more stable on Windows
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open camera at index {cam_index}")

    # Try to set properties
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, frame_width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, frame_height)
    cap.set(cv2.CAP_PROP_FPS, fps)

    actual_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    actual_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    actual_fps = cap.get(cv2.CAP_PROP_FPS)
    print(f"[INFO] Camera initialized at {actual_w}x{actual_h} @ {actual_fps:.1f} fps")

    return cap


def capture_grid_tiles(cap: cv2.VideoCapture,
                       rows: int = 8,
                       cols: int = 6,
                       output_dir: str = "tiles") -> None:
    """
    Capture a 6x8 grid of tiles (cols x rows) with visual confirmation for each tile.

    Controls while preview is open:
      - Move plate to correct row/col position
      - Press 'c' to capture and save current frame as this tile
      - Press 'n' to skip (no save, move to next tile)
      - Press 'q' to abort the whole capture session
    """

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    session_dir = os.path.join(output_dir, f"grid_{rows}x{cols}_{ts}")
    os.makedirs(session_dir, exist_ok=True)

    print(f"[INFO] Saving tiles to: {session_dir}")
    print(f"[INFO] Grid layout: rows = 0..{rows - 1}, cols = 0..{cols - 1}")
    print("[INFO] Controls:")
    print("       'c' = capture & save tile")
    print("       'n' = skip tile (no save, go to next)")
    print("       'q' = abort entire capture")

    cv2.namedWindow("Tile Preview", cv2.WINDOW_NORMAL)

    for r in range(rows):
        for c in range(cols):
            print("\n====================================================")
            print(f"[TILE] ROW {r}, COL {c}")
            print("Move the plate so your reference corner aligns with the correct tape marks.")
            print("Then look at the preview window and press:")
            print("  'c' to capture, 'n' to skip, 'q' to abort.")

            while True:
                ret, frame = cap.read()
                if not ret:
                    raise RuntimeError("Failed to read frame from camera.")

                cv2.imshow("Tile Preview", frame)
                key = cv2.waitKey(30) & 0xFF  # small delay to keep window responsive

                if key == ord('c'):
                    # Capture this tile
                    filename = os.path.join(session_dir, f"tile_r{r}_c{c}.png")
                    cv2.imwrite(filename, frame)
                    print(f"[SAVED] {filename}")
                    break  # move to next tile
                elif key == ord('n'):
                    print("[SKIP] Skipped this tile (no file saved).")
                    break  # move to next tile
                elif key == ord('q'):
                    print("[ABORT] User requested abort. Stopping capture.")
                    cv2.destroyAllWindows()
                    return  # exit the function entirely

    print("\n[INFO] Finished capturing all tiles.")
    cv2.destroyAllWindows()


def main():
    # -------- CONFIGURATION --------
    CAM_INDEX = 0        # if this opens the wrong camera, try 1, 2, etc.
    FRAME_WIDTH = 3840   # target 4K
    FRAME_HEIGHT = 2160
    FPS = 30

    ROWS = 8             # along 18.5 cm side (vertical, 0..7)
    COLS = 6             # along 24.3 cm side (horizontal, 0..5)

    OUTPUT_DIR = "tiles"
    # -------------------------------

    cap = None
    try:
        cap = init_camera(
            cam_index=CAM_INDEX,
            frame_width=FRAME_WIDTH,
            frame_height=FRAME_HEIGHT,
            fps=FPS
        )
        capture_grid_tiles(
            cap,
            rows=ROWS,
            cols=COLS,
            output_dir=OUTPUT_DIR
        )
    finally:
        if cap is not None:
            cap.release()
        cv2.destroyAllWindows()
        print("[INFO] Camera released and all windows closed.")


if __name__ == "__main__":
    main()
