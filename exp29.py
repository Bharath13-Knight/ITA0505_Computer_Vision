import cv2

DEFAULT_IMAGE_PATH = r"C:\Users\Admin\Downloads\SATURO GOJO.jpg"


def detect_eyes(image_path=DEFAULT_IMAGE_PATH, output_path="exp29_output.png", display=False):
    image = cv2.imread(image_path)
    if image is None:
        raise FileNotFoundError(f'Cannot read image file: {image_path}')

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blurred, 60, 255, cv2.THRESH_BINARY_INV)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    roi_top = int(image.shape[0] * 0.1)
    roi_bottom = int(image.shape[0] * 0.65)
    if roi_bottom <= roi_top:
        roi_bottom = image.shape[0]

    eye_boxes = 0
    for contour in contours:
        area = cv2.contourArea(contour)
        if area < 150:
            continue

        x, y, w, h = cv2.boundingRect(contour)
        if w <= 0 or h <= 0:
            continue

        if not (roi_top <= y <= roi_bottom):
            continue

        aspect_ratio = float(w) / h
        if not (0.2 <= aspect_ratio <= 1.2):
            continue

        if w < 12 or h < 12:
            continue

        cv2.rectangle(image, (x, y), (x + w, y + h), (255, 0, 0), 2)
        eye_boxes += 1

    saved = cv2.imwrite(output_path, image)
    if not saved:
        raise IOError(f"Failed to save output image to: {output_path}")

    if display:
        cv2.imshow("Eye Detection (No Cascade)", image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    return {"output_path": output_path, "eye_boxes": eye_boxes}


if __name__ == "__main__":
    result = detect_eyes(display=False)
    print(result)