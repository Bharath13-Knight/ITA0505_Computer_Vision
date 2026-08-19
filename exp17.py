import cv2
import numpy as np
import matplotlib.pyplot as plt

input_path = r"C:\Users\Admin\Downloads\istockphoto-1431835663-640_adpp_is.mp4"
image = cv2.imread(input_path)
if image is None:
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise FileNotFoundError(
            rf"Could not open image or video from {input_path}"
        )
    ret, image = cap.read()
    cap.release()
    if not ret or image is None:
        raise IOError(
            rf"Could not read a frame from video {input_path}"
        )

# Convert image into grayscale
gray_image = cv2.cvtColor(
    image,
    cv2.COLOR_BGR2GRAY
)

# Create kernel
kernel = np.ones((5, 5), np.uint8)

# Apply dilation
dilated_image = cv2.dilate(gray_image, kernel, iterations=1)

# Display images
plt.figure(figsize=(10, 4))

# Original Image
plt.subplot(1, 2, 1)
plt.imshow(gray_image, cmap="gray")
plt.title("Original Image")
plt.axis("off")

# Dilated Image
plt.subplot(1, 2, 2)
plt.imshow(dilated_image, cmap="gray")
plt.title("Dilated Image")
plt.axis("off")

plt.savefig("exp17_output.png", bbox_inches="tight")
print("Saved output to exp17_output.png")