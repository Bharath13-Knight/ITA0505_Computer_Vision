import numpy as np
import cv2


def create_colored_corners(image_size=(400, 600), output_path="exp32_output.png", display=False):
    height, width = image_size
    image = np.ones((height, width, 3), dtype=np.uint8) * 255
    box_h, box_w = height // 10, width // 10
    image[:box_h, :box_w] = [0, 0, 0]
    image[:box_h, -box_w:] = [255, 0, 0]
    image[-box_h:, :box_w] = [0, 255, 0]
    image[-box_h:, -box_w:] = [0, 0, 255]
    cv2.imwrite(output_path, image)
    if display:
        cv2.imshow("Colored Corners Image", image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    return output_path


if __name__ == "__main__":
    create_colored_corners(display=True)