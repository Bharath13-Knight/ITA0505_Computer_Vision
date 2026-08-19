import cv2

# Read video file
video = cv2.VideoCapture(r"C:\Users\Admin\Downloads\istockphoto-1431835663-640_adpp_is.mp4")

# Check video availability
if not video.isOpened():
    print("Error opening video")
    video.release()
    cv2.destroyAllWindows()
    exit(1)

while True:
    # Read frame
    ret, frame = video.read()
    if ret == False:
        break

    # Display video frame
    cv2.imshow("Normal Video", frame)

    # Wait for key input for 100 ms
    key = cv2.waitKey(100)

    # Slow motion
    if key == ord('s'):
        cv2.imshow("Slow Motion", frame)
        cv2.waitKey(200)

    # Fast motion
    if key == ord('f'):
        cv2.imshow("Fast Motion", frame)
        cv2.waitKey(10)

    # Exit
    if key == ord('q'):
        break

# Release resources
video.release()
cv2.destroyAllWindows()