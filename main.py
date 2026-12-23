import os

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

image = cv2.imread("g7.jpg")
if image is None:
    raise FileNotFoundError("Não foi possível abrir 'g7.jpg'. Verifique o caminho.")

def ordenar_pontos(pts):
    pts = pts.reshape(4, 2)
    soma = pts.sum(axis=1)
    diff = np.diff(pts, axis=1)

    return np.float32([
        pts[np.argmin(soma)],  # topo-esquerdo (tl)
        pts[np.argmin(diff)],  # topo-direito (tr)
        pts[np.argmax(soma)],  # base-direita (br)
        pts[np.argmax(diff)],  # base-esquerda (bl)
    ])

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

ponto_origem = ordenar_pontos(quadrilatero)

largura, altura = 1045, 932

ponto_destino = np.float32([
    [0, 0],
    [largura, 0],
    [largura, altura],
    [0, altura]
])

h = cv2.getPerspectiveTransform(ponto_origem, ponto_destino)
resultado = cv2.warpPerspective(image, h, (1045, 932))

stages = [
    ("1. Original", original_rgb, None),
    ("2. Grayscale", gray, "gray"),
    ("3. Threshold Binário", thresh, "gray"),
    # ("4. Canny Edges", edged, "gray"),
    (titulo_resultado, cv2.cvtColor(image, cv2.COLOR_BGR2RGB), None),
    ("5. Perspectiva (Homografia)", cv2.cvtColor(resultado, cv2.COLOR_BGR2RGB), None),
]

fig, axes = plt.subplots(2, 3, figsize=(15, 9))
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

  

  
