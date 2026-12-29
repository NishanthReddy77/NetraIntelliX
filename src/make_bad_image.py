import cv2

image = cv2.imread("data/train_images/001639a390f0.png")

blurred = cv2.GaussianBlur(
    image,
    (51, 51),
    0
)

cv2.imwrite(
    "results/blurry_test.png",
    blurred
)

print("Blurry test image created.")