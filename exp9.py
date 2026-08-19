import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DEFAULT_IMAGE_PATH = r"C:\Users\Admin\Downloads\SATURO GOJO.jpg"


def analyze_histogram(image_path=DEFAULT_IMAGE_PATH, output_path="exp9_output.png"):
    image = cv2.imread(image_path)
    if image is None:
        raise FileNotFoundError(f"Could not load image: {image_path}")

    color_channels = ('b', 'g', 'r')
    plt.figure(figsize=(10, 5))
    for i, color in enumerate(color_channels):
        histogram = cv2.calcHist([image], [i], None, [256], [0, 256])
        plt.plot(histogram, color=color, label=f"{color.upper()} Channel")
    plt.xlim([0, 256])
    plt.title("Color Histogram Analysis")
    plt.xlabel("Pixel Intensity")
    plt.ylabel("Frequency")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()
    return output_path


if __name__ == "__main__":
    print(analyze_histogram())