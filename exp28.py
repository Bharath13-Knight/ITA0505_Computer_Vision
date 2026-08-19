import cv2

DEFAULT_VIDEO_PATH = r"C:\Users\Admin\Downloads\56310-479197605.mp4"


def detect_vehicles(video_path=DEFAULT_VIDEO_PATH, output_path="exp28_output.png", display=False):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(f'Cannot open video file: {video_path}')

    frame_count = 0
    output_frame = None
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        frame_count += 1
        if frame_count > 30:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blurred, 50, 150)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for contour in contours:
            area = cv2.contourArea(contour)
            if area < 300:
                continue

            x, y, w, h = cv2.boundingRect(contour)
            if w <= 0 or h <= 0:
                continue

            aspect_ratio = float(w) / h
            if not (0.2 <= aspect_ratio <= 6.0):
                continue

            if w < 12 or h < 12:
                continue

            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        output_frame = frame
        saved = cv2.imwrite(output_path, output_frame)
        if not saved:
            raise IOError(f"Failed to save output image to: {output_path}")

        if display:
            cv2.imshow("Vehicle Detection", frame)
            if cv2.waitKey(30) & 0xFF == ord('q'):
                break

    cap.release()
    if display:
        cv2.destroyAllWindows()
    return output_path if output_frame is not None else None


if __name__ == "__main__":
    result = detect_vehicles(DEFAULT_VIDEO_PATH, output_path="exp28_output.png", display=False)
    print(f"Output saved to: {result}")
