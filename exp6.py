import cv2

DEFAULT_IMAGE_PATH = r"C:\Users\Admin\Downloads\SATURO GOJO.jpg"


def resize_images(image_path=DEFAULT_IMAGE_PATH, output_big="exp6_big.png", output_small="exp6_small.png", display=False):
    image = cv2.imread(image_path)
    if image is None:
        raise FileNotFoundError(f"Could not load image: {image_path}")

    bigger_image = cv2.resize(image, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR)
    smaller_image = cv2.resize(image, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    cv2.imwrite(output_big, bigger_image)
    cv2.imwrite(output_small, smaller_image)

    if display:
        cv2.imshow("Original Image", image)
        cv2.imshow("Bigger Image", bigger_image)
        cv2.imshow("Smaller Image", smaller_image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    return {"big": output_big, "small": output_small}


if __name__ == "__main__":
    resize_images(display=True)