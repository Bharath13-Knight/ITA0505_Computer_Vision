import cv2

try:
    import pytesseract
except ImportError:  # pragma: no cover
    pytesseract = None

DEFAULT_VIDEO_PATH = r"C:\Users\Admin\Downloads\istockphoto-1431835663-640_adpp_is.mp4"


def extract_text_from_video(video_path=DEFAULT_VIDEO_PATH, output_path="exp40_output.png", display=False):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video file: {video_path}")

    frames = []
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frames.append(frame)
    cap.release()

    if not frames:
        raise ValueError("No frames found in video.")

    first_frame = frames[0]
    gray_frame = cv2.cvtColor(first_frame, cv2.COLOR_BGR2GRAY)
    cv2.imwrite(output_path, gray_frame)

    if pytesseract is not None:
        text = pytesseract.image_to_string(gray_frame)
    else:
        text = "pytesseract is not installed; OCR output unavailable."
    print(text)

    if display:
        cv2.imshow('Extracted Text Frame', gray_frame)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    return output_path


if __name__ == "__main__":
    extract_text_from_video(DEFAULT_VIDEO_PATH, display=True)