import os

import cv2
import matplotlib.pyplot as plt

image = cv2.imread("somente-gabarito-cartao-sombreado.png")
if image is None:
    raise FileNotFoundError("Não foi possível abrir 'somente-gabarito-cartao-sombreado.png'. Verifique o caminho.")

gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
_, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)
# edged = cv2.Canny(gray, 30, 200)

contours, hierarchy = cv2.findContours(
    thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE
)

original_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
cv2.drawContours(image, contours, -1, (0, 255, 0), 3)

stages = [
    ("1. Original", original_rgb, None),
    ("2. Grayscale", gray, "gray"),
    ("3. Threshold Binário", thresh, "gray"),
    # ("4. Canny Edges", edged, "gray"),
    (f"5. Contornos ({len(contours)} encontrados)", cv2.cvtColor(image, cv2.COLOR_BGR2RGB), None),
]

fig, axes = plt.subplots(2, 3, figsize=(14, 9))
fig.suptitle(f"Etapas OpenCV — Número de contornos: {len(contours)}", fontsize=14)
for ax, (title, img, cmap) in zip(axes.flat, stages):
    ax.imshow(img, cmap=cmap)
    ax.set_title(title)
    ax.axis("off")

axes.flat[-1].axis("off")
plt.tight_layout()

os.makedirs("output", exist_ok=True)
plt.savefig("output/resultado.png", dpi=150)
plt.close(fig)

  

  
