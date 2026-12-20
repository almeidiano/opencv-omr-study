import os
import cv2
import matplotlib

# Backend sem interface gráfica (funciona igual no Windows, Ubuntu e Docker)
matplotlib.use("Agg")
import matplotlib.pyplot as plt

img = cv2.imread("somente-gabarito-cartao-sombreado.png", cv2.IMREAD_GRAYSCALE)
if img is None:
    raise FileNotFoundError("Não foi possível abrir 'somente-gabarito-cartao-sombreado.png'. Verifique o caminho.")

# cv2.threshold retorna uma tupla: (valor_limiar, imagem_binaria)
# _, threshold = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)
# _, threshold = cv2.adaptiveThreshold(img, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 41, 10)

adaptiveThreshold = cv2.adaptiveThreshold(
    img, 255, 
    cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
    cv2.THRESH_BINARY, 
    41, 10)

os.makedirs("output", exist_ok=True)
output_path = os.path.join("output", "somente-gabarito-cartao-sombreado-resultado.png")

fig, axes = plt.subplots(1, 2, figsize=(10, 5))
axes[0].imshow(img, cmap="gray")
axes[0].set_title("Original (Grayscale)")
axes[0].axis("off")

axes[1].imshow(adaptiveThreshold, cmap="gray")
axes[1].set_title("adaptiveThreshold (127)")
axes[1].axis("off")

plt.tight_layout()
plt.savefig(output_path, dpi=150)
plt.close(fig)0

print(f"Resultado salvo em: {output_path}")