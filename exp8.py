import cv2

DEFAULT_IMAGE_PATH = r"C:\Users\Admin\Downloads\SATURO GOJO.jpg"


def flip_and_rotate(image_path=DEFAULT_IMAGE_PATH, output_path="exp8_output.png", display=False):
    image = cv2.imread(image_path)
    if image is None:
        raise FileNotFoundError(f"Could not load image: {image_path}")

    flipped_image = cv2.flip(image, 1)
    rotated_image = cv2.rotate(flipped_image, cv2.ROTATE_180)
    cv2.imwrite(output_path, rotated_image)

    if display:
        cv2.imshow("Original Image", image)
        cv2.imshow("Rotated 180-degree Clockwise Along Y-axis", rotated_image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    return output_path


if __name__ == "__main__":
    flip_and_rotate(display=True)