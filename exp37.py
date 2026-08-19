import cv2
import numpy as np

DEFAULT_IMAGE_PATH = r"C:\Users\Admin\Downloads\SATURO GOJO.jpg"


def subtract_foreground(image_path=DEFAULT_IMAGE_PATH, lower_color=(0, 50, 50), upper_color=(120, 255, 255), output_path="exp37_output.png", display=False):
    image = cv2.imread(image_path)
    if image is None:
        raise FileNotFoundError(f"Could not load image: {image_path}")
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    lower_bound = np.array(lower_color, dtype=np.uint8)
    upper_bound = np.array(upper_color, dtype=np.uint8)
    mask = cv2.inRange(hsv, lower_bound, upper_bound)
    background = cv2.bitwise_and(image, image, mask=mask)
    cv2.imwrite(output_path, background)
    if display:
        cv2.imshow("Original Image", image)
        cv2.imshow("Foreground Subtracted Image (Only Background)", background)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    return output_path


if __name__ == "__main__":
    subtract_foreground(display=True)