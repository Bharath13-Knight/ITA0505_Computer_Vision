import cv2

DEFAULT_IMAGE_PATH = r"C:\Users\Admin\Downloads\SATURO GOJO.jpg"


def grayscale_conversion(image_path=DEFAULT_IMAGE_PATH, output_path="exp5_output.png", display=False):
    image = cv2.imread(image_path)
    if image is None:
        raise FileNotFoundError(f"Could not load image: {image_path}")

    gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    cv2.imwrite(output_path, gray_image)

    if display:
        cv2.imshow("Original Image", image)
        cv2.imshow("Grayscale Image", gray_image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    return output_path


if __name__ == "__main__":
    grayscale_conversion(display=True)