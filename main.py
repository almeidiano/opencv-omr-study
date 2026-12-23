import os

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

image = cv2.imread("cartao.jpg")
if image is None:
    raise FileNotFoundError("Não foi possível abrir 'cartao.jpg'. Verifique o caminho.")

gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
blured = cv2.GaussianBlur(gray, (5, 5), 0)
thresh = cv2.adaptiveThreshold(
    blured, 255, 
    cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
    cv2.THRESH_BINARY_INV, 
    41, 10)

contours, hierarchy = cv2.findContours(
    thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE
)

original_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

contours = sorted(contours, key=cv2.contourArea, reverse=True)

quadrilatero = None
for cnt in contours:
    if cv2.contourArea(cnt) < 1000:
        continue
    perimeter = cv2.arcLength(cnt, True)
    approx = cv2.approxPolyDP(cnt, 0.02 * perimeter, True)

    if len(approx) == 4 and cv2.isContourConvex(approx):
        quadrilatero = approx
        break

if quadrilatero is not None:
    cv2.drawContours(image, [quadrilatero], -1, (0, 255, 0), 3)
    titulo_resultado = f"4. Maior Quadrilátero (área: {int(cv2.contourArea(quadrilatero))})"

stages = [
    ("1. Original", original_rgb, None),
    ("2. Grayscale", gray, "gray"),
    ("3. Threshold Binário", thresh, "gray"),
    # ("4. Canny Edges", edged, "gray"),
    (titulo_resultado, cv2.cvtColor(image, cv2.COLOR_BGR2RGB), None),
]

fig, axes = plt.subplots(2, 2, figsize=(12, 9))
fig.suptitle(f"Etapas OpenCV — Número de contornos: {len(contours)}", fontsize=14)
for ax, (title, img, cmap) in zip(axes.flat, stages):
    ax.imshow(img, cmap=cmap)
    ax.set_title(title)
    ax.axis("off")

for ax in axes.flat[len(stages):]:
    ax.axis("off")
plt.tight_layout()

os.makedirs("output", exist_ok=True)
plt.savefig("output/resultado.png", dpi=150)
plt.close(fig)

  

  
