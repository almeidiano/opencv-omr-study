import cv2
import numpy as np

# 1. Cria uma imagem sintética 200x200 com formas geométricas (ótima para ver serrilhado)
img = np.zeros((200, 200, 3), dtype=np.uint8)
cv2.circle(img, (100, 100), 80, (255, 255, 255), 2)
cv2.circle(img, (100, 100), 40, (0, 255, 0), -1)
cv2.line(img, (0, 0), (200, 200), (0, 0, 255), 2)

# 2. Teste de AMPLIAÇÃO (Upscaling: 200x200 -> 400x400)
up_nearest = cv2.resize(img, (400, 400), interpolation=cv2.INTER_NEAREST)
up_linear  = cv2.resize(img, (400, 400), interpolation=cv2.INTER_LINEAR)
up_cubic   = cv2.resize(img, (400, 400), interpolation=cv2.INTER_CUBIC)

# 3. Teste de REDUÇÃO (Downscaling: 200x200 -> 50x50)
# Ampliamos de volta com NEAREST apenas para você conseguir enxergar os pixels grandes na tela
down_nearest = cv2.resize(cv2.resize(img, (50, 50), interpolation=cv2.INTER_NEAREST), (400, 400), interpolation=cv2.INTER_NEAREST)
down_area    = cv2.resize(cv2.resize(img, (50, 50), interpolation=cv2.INTER_AREA), (400, 400), interpolation=cv2.INTER_NEAREST)

# Adiciona legendas nas imagens
font = cv2.FONT_HERSHEY_SIMPLEX
cv2.putText(up_nearest, "UP: NEAREST (Serrilhado)", (10, 30), font, 0.7, (255, 255, 0), 2)
cv2.putText(up_linear,  "UP: LINEAR (Suave)",       (10, 30), font, 0.7, (255, 255, 0), 2)
cv2.putText(up_cubic,   "UP: CUBIC (Nitido)",       (10, 30), font, 0.7, (255, 255, 0), 2)
cv2.putText(down_nearest, "DOWN: NEAREST (Quebrado)", (10, 30), font, 0.7, (0, 255, 255), 2)
cv2.putText(down_area,    "DOWN: AREA (Preservado)",  (10, 30), font, 0.7, (0, 255, 255), 2)

# Junta as janelas lado a lado
comparacao_up = np.hstack([up_nearest, up_linear, up_cubic])
comparacao_down = np.hstack([down_nearest, down_area])

cv2.imshow("Comparacao Upscaling (Ampliacao)", comparacao_up)
cv2.imshow("Comparacao Downscaling (Reducao)", comparacao_down)

# Aguarda qualquer tecla para fechar as janelas
cv2.waitKey(0)
cv2.destroyAllWindows()
