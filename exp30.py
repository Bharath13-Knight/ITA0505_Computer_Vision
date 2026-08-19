import cv2

DEFAULT_IMAGE_PATH = r"C:\Users\Admin\Downloads\SATURO GOJO.jpg"


def detect_smile(image_path=DEFAULT_IMAGE_PATH, output_path="exp30_output.png", display=False):
    image = cv2.imread(image_path)
    if image is None:
        raise FileNotFoundError(f"Could not load image: {image_path}")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blurred, 70, 255, cv2.THRESH_BINARY_INV)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    mouth_boxes = 0
    for contour in contours:
        area = cv2.contourArea(contour)
        if area < 200:
            continue

        x, y, w, h = cv2.boundingRect(contour)
        if w <= 0 or h <= 0:
            continue

        if not (0.6 <= float(w) / h <= 2.5):
            continue

        if y < image.shape[0] * 0.4:
            continue

        if w < 20 or h < 10:
            continue

        cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)
        mouth_boxes += 1

    saved = cv2.imwrite(output_path, image)
    if not saved:
        raise IOError(f"Failed to save output image to: {output_path}")

    if display:
        cv2.imshow("Smile Detection (No Cascade)", image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    return {"output_path": output_path, "mouth_boxes": mouth_boxes}


if __name__ == "__main__":
    result = detect_smile(display=False)
    print(result)