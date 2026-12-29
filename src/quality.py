import cv2


def assess_image_quality(image_path):
    image = cv2.imread(image_path)

    if image is None:
        return "UNUSABLE", "Image could not be loaded. Please recapture the fundus image."

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Focus estimate using Laplacian variance
    focus_score = cv2.Laplacian(gray, cv2.CV_64F).var()
    print(f"Focus score: {focus_score:.2f}")

    # Very dark / very bright images
    mean_intensity = gray.mean()

    if focus_score < 1:
        return "UNUSABLE", "Image appears too blurry. Keep the camera steady and refocus before recapture."

    if mean_intensity < 25:
        return "UNUSABLE", "Image appears too dark. Improve illumination and recapture."

    if mean_intensity > 235:
        return "UNUSABLE", "Image appears overexposed. Reduce excessive illumination and recapture."

    return "GRADEABLE", "Image quality is acceptable."


if __name__ == "__main__":
    import sys

    status, message = assess_image_quality(sys.argv[1])

    print(f"Quality: {status}")
    print(f"Message: {message}")