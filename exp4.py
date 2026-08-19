import cv2

DEFAULT_IMAGE_PATH = r"C:\Users\Admin\Downloads\SATURO GOJO.jpg"


def histogram_equalization(image_path=DEFAULT_IMAGE_PATH, output_path="exp4_output.png", display=False):
    image = cv2.imread(image_path)
    if image is None:
        raise FileNotFoundError(f"Could not load image: {image_path}")

    gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    equalized_image = cv2.equalizeHist(gray_image)
    cv2.imwrite(output_path, equalized_image)

    if display:
        cv2.imshow("Original Grayscale Image", gray_image)
        cv2.imshow("Histogram Equalized Image", equalized_image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    return output_path


if __name__ == "__main__":
    histogram_equalization(display=True)