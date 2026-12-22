import os

import cv2
import matplotlib.pyplot as plt

image = cv2.imread("cartao.jpg")
if image is None:
    raise FileNotFoundError("Não foi possível abrir 'cartao.jpg'. Verifique o caminho.")

original_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
blurred = cv2.GaussianBlur(gray, (5, 5), 5)

thresh = cv2.adaptiveThreshold(
    blurred, 255, 
    cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
    cv2.THRESH_BINARY_INV, 
    41, 10)
# edged = cv2.Canny(gray, 30, 200)

contours, hierarchy = cv2.findContours(
    thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE
)

quadrilateros = 0
for cnt in contours:
    # Ignorar ruídos muito pequenos
    area = cv2.contourArea(cnt)
    if area < 1000:
        continue

    # Aproximar o polígono (epsilon = 2% do perímetro)
    perimetro = cv2.arcLength(cnt, True)
    approx = cv2.approxPolyDP(cnt, 0.02 * perimetro, True)

    # Verificar se possui 4 vértices e é convexo
    if len(approx) == 4 and cv2.isContourConvex(approx):
        quadrilateros += 1
        # Desenhar o quadrilátero em verde
        cv2.drawContours(image, [approx], -1, (0, 255, 0), 3)

        # (Opcional) Diferenciar quadrado de retângulo pela proporção
        x, y, w, h = cv2.boundingRect(approx)
        aspect_ratio = float(w) / h
        tipo = "Quadrado" if 0.95 <= aspect_ratio <= 1.05 else "Retangulo/Quadrilatero"
        
        cv2.putText(image, tipo, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

stages = [
    ("1. Original", original_rgb, None),
    ("2. Grayscale", gray, "gray"),
    ("3. Gaussian Blur", blurred, "gray"),
    ("4. Threshold Binário", thresh, "gray"),
    (f"5. Quadriláteros ({quadrilateros})", cv2.cvtColor(image, cv2.COLOR_BGR2RGB), None),
]

fig, axes = plt.subplots(2, 3, figsize=(14, 9))
fig.suptitle(
    f"Etapas OpenCV — Contornos: {len(contours)} | Quadriláteros: {quadrilateros}",
    fontsize=14,
)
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