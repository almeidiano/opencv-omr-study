# Pipeline que será utilizado de acordo com meus estudos: 
1. (Pré-processamento) - Converter para escala de cinza usando cv2.cvtColor. Isso irá remover cores da imagem, restando apenas o que importa: formas, geometrias, etc. 
2. (Suavizar/binarizar) - Para que tenhamos uma imagem com baixo custo computacional e eficaz, transformamos tudo o que for muito escuro em branco em 0 e claro em 255). Utiliza-se o cv2.adaptativeThreshold, que funciona melhor com sombras.
3. (Extração de Contornos) - Utilizaremos cv2.findContours para mapear o perímetro das formas detectadas.

# Resumido:
carrega imagem → cvtColor (cinza) → GaussianBlur (opcional) → adaptiveThreshold (com THRESH_BINARY_INV) → findContours
