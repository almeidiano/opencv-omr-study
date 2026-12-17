import os
import cv2
import numpy as np
import matplotlib

# Backend sem interface gráfica (funciona igual no Windows, Ubuntu e Docker)
matplotlib.use("Agg")
import matplotlib.pyplot as plt

img = cv2.imread("cartao-sombreado.jpg", cv2.IMREAD_GRAYSCALE)
if img is None:
    raise FileNotFoundError("Não foi possível abrir 'cartao-sombreado.jpg'. Verifique o caminho.")

kernel = np.ones((5, 5), np.uint8)
img_erosion = cv2.erode(img, kernel, iterations=1)

os.makedirs("output", exist_ok=True)
output_path = os.path.join("output", "resultado-erosion.png")

fig, axes = plt.subplots(1, 2, figsize=(10, 5))
axes[0].imshow(img, cmap="gray")
axes[0].set_title("Original Image")
axes[0].axis("off")

axes[1].imshow(img_erosion, cmap="gray")
axes[1].set_title("After Erosion (5x5)")
axes[1].axis("off")

plt.tight_layout()
plt.savefig(output_path, dpi=150)
plt.close(fig)

print(f"Resultado salvo em: {output_path}")
