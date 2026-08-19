import cv2

DEFAULT_IMAGE_PATH = r"C:\Users\Admin\Downloads\SATURO GOJO.jpg"


def detect_faces(image_path=DEFAULT_IMAGE_PATH, output_path="exp27_output.png", display=False):
    image = cv2.imread(image_path)
    if image is None:
        raise FileNotFoundError(f"Could not load image: {image_path}")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    for contour in contours:
        area = cv2.contourArea(contour)
        if area > 500:
            x, y, w, h = cv2.boundingRect(contour)
            cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)

    cv2.imwrite(output_path, image)
    if display:
        cv2.imshow("Face Detection", image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    return {"output_path": output_path, "count": len(contours)}


if __name__ == "__main__":
    result = detect_faces(display=True)
    print(result)