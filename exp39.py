import cv2

DEFAULT_VIDEO_PATH = r"C:\Users\Admin\Downloads\istockphoto-1431835663-640_adpp_is.mp4"


def play_video_reverse_slow_motion(video_path=DEFAULT_VIDEO_PATH, delay_ms=100, display=False):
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

    output_paths = []
    for index, frame in enumerate(reversed(frames[:30])):
        output_path = f'exp39_{index}.png'
        cv2.imwrite(output_path, frame)
        output_paths.append(output_path)
        if display:
            cv2.imshow("Reverse Slow Motion", frame)
            if cv2.waitKey(delay_ms) & 0xFF == ord("q"):
                break

    if display:
        cv2.destroyAllWindows()
    return output_paths


if __name__ == "__main__":
    play_video_reverse_slow_motion(DEFAULT_VIDEO_PATH, delay_ms=100, display=True)
