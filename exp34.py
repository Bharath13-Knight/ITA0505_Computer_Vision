import numpy as np
import cv2


def create_circle_image(image_size=(400, 600), output_path="exp34_output.png", display=False):
    height, width = image_size
    image = np.ones((height, width, 3), dtype=np.uint8) * 255
    center = (width // 2, height // 2)
    radius = min(width, height) // 4
    cv2.circle(image, center, radius, (0, 0, 255), 2)
    cv2.imwrite(output_path, image)
    if display:
        cv2.imshow("Circle Image", image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    return output_path


if __name__ == "__main__":
    create_circle_image(display=True)