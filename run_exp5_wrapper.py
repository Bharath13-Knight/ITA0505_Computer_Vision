import runpy
import traceback
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parent
scripts = sorted(root.glob("exp*.py"))

for stale in root.glob("*output*.txt"):
    try:
        stale.unlink()
    except OSError:
        pass

for stale in root.glob("exp*_output.png"):
    try:
        stale.unlink()
    except OSError:
        pass

if not scripts:
    raise SystemExit("No exp*.py files found in the workspace.")

for script in scripts:
    output_file = root / f"{script.stem}_output.png"
    print(f"Running: {script.name}")

    original_imshow = cv2.imshow
    original_waitkey = cv2.waitKey
    original_destroy_all = cv2.destroyAllWindows
    original_show = plt.show
    last_image = None

    def save_last_image(image):
        nonlocal last_image
        if image is None:
            return
        try:
            if isinstance(image, np.ndarray):
                last_image = image.copy()
                cv2.imwrite(str(output_file), last_image)
            elif hasattr(image, "save"):
                last_image = image
                image.save(output_file)
        except Exception:
            pass

    def patched_imshow(win_name, image):
        save_last_image(image)
        return original_imshow(win_name, image)

    def patched_waitkey(*args, **kwargs):
        return original_waitkey(*args, **kwargs)

    def patched_destroy_all(*args, **kwargs):
        return original_destroy_all(*args, **kwargs)

    def patched_show(*args, **kwargs):
        try:
            fig = plt.gcf()
            if fig is not None:
                fig.savefig(output_file, bbox_inches="tight")
        except Exception:
            pass
        return original_show(*args, **kwargs)

    cv2.imshow = patched_imshow
    cv2.waitKey = patched_waitkey
    cv2.destroyAllWindows = patched_destroy_all
    plt.show = patched_show

    try:
        runpy.run_path(str(script), run_name="__main__")
        if last_image is not None and isinstance(last_image, np.ndarray):
            cv2.imwrite(str(output_file), last_image)
        if output_file.exists():
            print(f"Saved real output for {script.name} to {output_file}")
        else:
            print(f"No final image produced for {script.name}")
    except Exception:
        traceback.print_exc()
    finally:
        cv2.imshow = original_imshow
        cv2.waitKey = original_waitkey
        cv2.destroyAllWindows = original_destroy_all
        plt.show = original_show

print(f"Completed all {len(scripts)} experiment scripts.")
