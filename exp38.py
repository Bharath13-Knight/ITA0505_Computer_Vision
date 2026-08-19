import cv2

DEFAULT_IMAGE_PATH = r"C:\Users\Admin\Downloads\SATURO GOJO.jpg"


def count_faces(image_path=DEFAULT_IMAGE_PATH, output_path="exp38_output.png", display=False):
    image = cv2.imread(image_path)
    if image is None:
        raise FileNotFoundError(f"Cannot load image: {image_path}")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blurred, 80, 255, cv2.THRESH_BINARY_INV)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    face_count = 0
    for contour in contours:
        area = cv2.contourArea(contour)
        if area < 1200:
            continue

        x, y, w, h = cv2.boundingRect(contour)
        if w <= 0 or h <= 0:
            continue

        aspect_ratio = float(w) / h
        if not (0.5 <= aspect_ratio <= 1.6):
            continue

        if w < 30 or h < 30:
            continue

        cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)
        face_count += 1

    saved = cv2.imwrite(output_path, image)
    if not saved:
        raise IOError(f"Failed to save output image to: {output_path}")

    if display:
        cv2.imshow("Face Detection (No Cascade)", image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    return face_count


if __name__ == "__main__":
    count = count_faces(display=False)
    print(f"Number of faces detected: {count}")
