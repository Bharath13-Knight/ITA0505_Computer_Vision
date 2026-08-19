import cv2

DEFAULT_IMAGE_PATH = r"C:\Users\Admin\Downloads\SATURO GOJO.jpg"


def detect_watch(image_path=DEFAULT_IMAGE_PATH, output_path="exp25_output.png", display=False):
    image = cv2.imread(image_path)
    if image is None:
        raise FileNotFoundError(f"Could not load image: {image_path}")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if contours:
        largest = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(largest)
        cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)

    cv2.imwrite(output_path, image)
    if display:
        cv2.imshow("Detected Region", image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    return {"output_path": output_path, "count": len(contours)}


if __name__ == "__main__":
    result = detect_watch(display=True)
    print(result)
    print(f"Output saved to: {result['output_path']}")
