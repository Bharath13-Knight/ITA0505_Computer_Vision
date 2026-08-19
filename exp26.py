import cv2

DEFAULT_VIDEO_PATH = r"C:\Users\Admin\Downloads\istockphoto-1431835663-640_adpp_is.mp4"


def reverse_video(input_video_path=DEFAULT_VIDEO_PATH, output_video_path="exp26_output.mp4"):
    cap = cv2.VideoCapture(input_video_path)
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video file: {input_video_path}")

    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output_video_path, fourcc, fps, (frame_width, frame_height))
    frames = []

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frames.append(frame)
    cap.release()

    for frame in reversed(frames):
        out.write(frame)
    out.release()
    print(f"Reversed video saved as: {output_video_path}")
    return output_video_path


if __name__ == "__main__":
    reverse_video(DEFAULT_VIDEO_PATH, "exp26_output.mp4")