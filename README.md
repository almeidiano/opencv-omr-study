# OpenCV OMR Study

<p align="center">
  <img src="https://img.shields.io/badge/progresso-45%25-2ea44f?style=for-the-badge" alt="Progresso 45%">
  <img src="https://img.shields.io/badge/etapas-19%2F42-blue?style=for-the-badge" alt="19 de 42 etapas">
  <img src="https://img.shields.io/badge/n%C3%ADvel-intermedi%C3%A1rio-orange?style=for-the-badge" alt="Nível intermediário">
</p>

```text
Progresso geral   █████████░░░░░░░░░░░  45%   (19/42)

Etapa 1 · Fundamentos            ████████████████████ 100%  (5/5)
Etapa 2 · Pré-processamento      ████████████████████ 100%  (6/6)
Etapa 3 · Geometria/perspectiva  ████████████████████ 100%  (7/7)
Etapa 4 · Bolhas                 ██░░░░░░░░░░░░░░░░░░  13%  (1/8)
Etapa 5 · React Native           ░░░░░░░░░░░░░░░░░░░░   0%  (0/7)
Etapa 6 · Algoritmo final        ░░░░░░░░░░░░░░░░░░░░   0%  (0/9)
```

Repositório de estudos práticos de **Visão Computacional com OpenCV** aplicados à leitura automática de cartões-resposta / gabaritos (**OMR — Optical Mark Recognition**).

O objetivo é construir o conhecimento de forma progressiva em **Python + OpenCV** — entendendo cada etapa visualmente — até chegar em um algoritmo robusto capaz de identificar alternativas marcadas, vazias e ambíguas, preparando a base para implementação em **TypeScript / React Native**.

---

## Onde o Samuel está nos estudos

> Atualizado em 21/12/2026 · autor: **Samuel de Almeida** ([@almeidiano](https://github.com/almeidiano))

**Samuel até agora** já fechou as três primeiras etapas da trilha: entende imagens como matrizes de pixels, domina o pré-processamento (blur, threshold global e adaptativo, erosão, dilatação, abertura e fechamento) e já passou por bordas, Canny, contornos e perspectiva. Na Etapa 4 começou pela **área e perímetro dos contornos**.

**O que ele já praticou em código** (cada tema numa branch):

| Branch | O que Samuel fez |
| :--- | :--- |
| `refactor/matplotlib-base` | Trocou as janelas do `cv2.imshow` por figuras do Matplotlib salvas em `output/`, com volume montado no Docker (já está na `main`). |
| `threshold` | Passou do threshold binário (127) para o `adaptiveThreshold` numa foto com sombra, criou um *playground* web (`web_threshold.py`, em `http://localhost:8000`) para testar `blockSize` e `C` ao vivo e escreveu `threshold.txt`. |
| `erosion/dilating` | Aplicou `cv2.erode` e `cv2.dilate` com kernel 5×5 no cartão sombreado e comparou o antes/depois. |
| `morph/open-closed` | Adicionou controles de `MORPH_OPEN` / `MORPH_CLOSE` ao *playground* e testou o `adaptiveThreshold` recortando só a área do gabarito. |
| `contours` | Montou o primeiro pipeline completo: cinza → `adaptiveThreshold` (`THRESH_BINARY_INV`, 41, 10) → `findContours` (`RETR_EXTERNAL`), desenhando e contando os contornos. Comparou também threshold com Canny. |
| `mobile` | Levou a detecção do maior quadrilátero para um app Android em Expo, com `react-native-fast-opencv` e `react-native-vision-camera`. |

**O que ainda falta:**
- **Etapa 4:** `boundingRect`, proporção largura/altura, circularidade, `minEnclosingCircle`, distância euclidiana e, o mais importante, um critério para dizer se a bolha está preenchida.
- **Etapa 5:** levar o OpenCV para o React Native (`Mat`, `MatVector`, `release()`, etc.).
- **Etapa 6:** juntar tudo num algoritmo que devolve as respostas em JSON e testar com fotos variadas.
- O Marco 3 (retificar o cartão com `getPerspectiveTransform` / `warpPerspective`) ainda não aparece em código; o próximo passo natural é filtrar os contornos do pipeline da branch `contours` por área e circularidade.

---

## Anotações de estudo

Resumo dos arquivos de texto que Samuel escreveu, tanto na `main` quanto nas outras branches.

### Pipeline atual ([`pipeline.md`](pipeline.md))

```text
carrega imagem → cvtColor (cinza) → GaussianBlur (opcional) → adaptiveThreshold (THRESH_BINARY_INV) → findContours
```

### Threshold (`threshold.txt`, branches `threshold` e `morph/open-closed`)
- Transforma a imagem em cinza numa imagem binária (0 ou 255), o que facilita achar contornos e bordas e deixa o processamento mais leve.
- Olha cada pixel sozinho, então pode deixar "sujeira" no fundo ou "buracos" nos objetos quando há sombra.
- **Global:** bom quando a luz é uniforme.
- **Adaptativo:** bom para fotos com sombra, reflexo ou luz irregular. É o escolhido para este projeto.

### Canny em 4 passos ([`etapa-canny`](etapa-canny))
1. **Redução de ruído** com filtro gaussiano.
2. **Gradientes** calculados com o operador Sobel.
3. **Afinamento das bordas** (*non-maximum suppression*), até cada borda ter cerca de 1 pixel de espessura.
4. **Histerese:** dois limites decidem o que é borda de verdade e o que é ruído.

### Threshold vs Canny (`threshold-vs-canny-edge`, branch `contours`)
- **`adaptiveThreshold`** separa regiões inteiras: uma bolha marcada vira um círculo sólido e uma vazia vira só um anel. É o ideal para **classificar as bolhas**.
- **`Canny`** desenha só a casca fina dos objetos, então bolha cheia e vazia ficam quase iguais. É mais útil para achar **as bordas do cartão** e alinhar a perspectiva.

### Glossário ([`glossario`](glossario))
- **Ruído:** variação indesejada que atrapalha identificar os objetos.
- **Filtro gaussiano:** desfoque suave que tira ruído sem destruir as bordas principais.
- **Kernel:** matriz pequena que percorre a imagem como uma janela e muda cada pixel com base nos vizinhos.
- **Borda:** lugar onde a intensidade muda bruscamente de um pixel para o vizinho.
- **Contorno:** curva fechada e ordenada que delimita um objeto inteiro.
- **Operador Sobel:** usa dois kernels (horizontal e vertical) para detectar mudanças bruscas.

---

## Python (`main.py`) e app mobile (`mobile/`)

O repositório tem duas partes com propósitos diferentes:

| Parte | Propósito |
| :--- | :--- |
| [`main.py`](main.py) | **Laboratório de estudo.** Roda sobre uma foto fixa (`cartao.jpg`) e salva cada etapa em `output/resultado.png`, para entender e ajustar os parâmetros visualmente. |
| [`mobile/`](mobile/README.md) | **Aplicação prática.** App Expo (React Native) que escaneia o cartão com a câmera, como um leitor de QR code, e captura sozinho o quadro que envolve as bolhas. |

O app usa a versão do `main.py` que detecta o maior quadrilátero, estudada em branch própria e **ainda não mesclada na `main`**. A sequência e os parâmetros do OpenCV são os mesmos:

```text
cinza → GaussianBlur (5×5) → adaptiveThreshold (41, 10) → findContours → approxPolyDP → maior quadrilátero convexo
```

O fluxo de trabalho é validar a ideia primeiro no `main.py` e só depois portá-la para [`mobile/src/detectarQuadrilatero.ts`](mobile/src/detectarQuadrilatero.ts). Uma mudança de parâmetro em um lado não se reflete no outro: é preciso replicá-la.

As diferenças do app (escolha do quadro interno, área mínima e tempo de estabilidade) e as instruções para rodar no Android estão no [README do app](mobile/README.md).

---

## Como executar o projeto (Windows 11 e Ubuntu)

O projeto usa Docker com **volume montado** (`./:/app`) e **Matplotlib** salvando as figuras em `output/resultado.png`. Assim:
- Você edita o `main.py` e vê o resultado na hora, **sem precisar refazer `docker build`** a cada alteração.
- Não depende de servidor X11 (VcXsrv) no Windows 11 nem de WSL — funciona igual no **Windows 11 (PowerShell)** e no **Ubuntu**.
- Basta deixar `output/resultado.png` aberto em uma aba do editor/IDE para atualizar automaticamente a cada execução.

### 1. Build da imagem (apenas na primeira vez ou se alterar `requirements.txt` / `Dockerfile`)

```bash
docker build -t opencv-interpolation .
```

### 2. Executar no Windows 11 (PowerShell)

```powershell
.\run.ps1
```

### 3. Executar no Ubuntu / Linux

```bash
chmod +x run.sh
./run.sh
```

---

## Trilha de Estudos — Leitura Automática de Cartões-Resposta

> **Regra de ouro:** não avance simplesmente porque leu o conteúdo. Avance quando conseguir demonstrar que entendeu o conceito na prática.

**Progresso atual:** 19 de 42 etapas concluídas (~45% · Intermediário)

### Etapa 1 — Fundamentos de imagens (`5/5`)
- [x] Entender imagens como matrizes de pixels
- [x] Diferenciar RGB, BGR, RGBA e Grayscale
- [x] Entender coordenadas X/Y e linhas/colunas
- [x] Compreender `uint8` e intensidade dos pixels
- [x] Entender `resize` e interpolação

### Etapa 2 — Pré-processamento (`6/6`)
- [x] Entender o que é um kernel
- [x] Compreender Gaussian Blur
- [x] Diferenciar threshold global e adaptativo
- [x] Entender `blockSize` e `C`
- [x] Compreender erosão e dilatação
- [x] Diferenciar `MORPH_OPEN` e `MORPH_CLOSE`

### Etapa 3 — Geometria e perspectiva (`7/7`)
- [x] Entender o conceito de bordas
- [x] Compreender o funcionamento do Canny
- [x] Entender o que são contornos
- [x] Compreender `findContours`
- [x] Entender aproximação de polígonos
- [x] Identificar quadriláteros
- [x] Entender transformação de perspectiva e homografia

### Etapa 4 — Detecção e classificação de bolhas (`1/8`)
- [x] Entender área e perímetro de um contorno
- [ ] Compreender `boundingRect`
- [ ] Entender proporção largura/altura
- [ ] Compreender circularidade
- [ ] Compreender `minEnclosingCircle`
- [ ] Compreender distância euclidiana
- [ ] Entender a diferença entre preenchimento interno e externo
- [ ] Desenvolver um critério para classificar bolhas preenchidas

### Etapa 5 — Integração com React Native (`0/7`)
- [ ] Conhecer `Mat` e seus canais
- [ ] Conhecer `MatVector` e `PointVector`
- [ ] Executar funções OpenCV pelo React Native
- [ ] Entender `toJSValue`
- [ ] Entender `matToBuffer`
- [ ] Compreender gerenciamento de memória e `release()`
- [ ] Transferir os dados necessários para TypeScript

### Etapa 6 — Construção do algoritmo (`0/9`)
- [ ] Carregar uma imagem de cartão-resposta
- [ ] Normalizar a orientação e perspectiva
- [ ] Pré-processar a imagem
- [ ] Detectar a região das alternativas
- [ ] Identificar e organizar as bolhas por questão
- [ ] Calcular o preenchimento de cada bolha
- [ ] Classificar respostas marcadas, vazias e ambíguas
- [ ] Gerar um objeto JSON com as respostas
- [ ] Testar com fotos em condições variadas

---

## Dificuldade e Ordem de Aprendizagem

| Nível | Conteúdo | Dificuldade |
| :---: | :--- | :--- |
| 1 | Matrizes, pixels e cores | Fácil |
| 2 | Blur e threshold | Fácil |
| 3 | Morfologia matemática | Fácil |
| 4 | Bordas e contornos | Médio |
| 5 | Geometria e perspectiva | Médio |
| 6 | Métricas e circularidade | Médio |
| 7 | Classificação de preenchimento | Médio |
| 8 | Integração OpenCV + React Native | Avançado |
| 9 | Algoritmo completo e robustez | Avançado |

---

## Como estudar cada etapa

1. **Entender o conceito:** leia ou assista a uma explicação curta até conseguir explicar com suas próprias palavras.
2. **Visualizar na prática:** use imagens reais, experimente parâmetros do OpenCV e observe como a saída muda.
3. **Aplicar no projeto:** identifique onde aquele conceito aparece no algoritmo do cartão-resposta e explique por que ele está sendo utilizado.

---

## Marcos Práticos do Projeto

- **Marco 1 — Manipulação de imagens (após Etapa 1):** carregar uma foto, converter para grayscale, redimensionar e visualizar os pixels.
- **Marco 2 — Limpeza da imagem (após Etapa 2):** transformar uma foto com sombras em uma imagem binária utilizável.
- **Marco 3 — Retificação do cartão (após Etapa 3):** detectar os quatro cantos do cartão e transformá-lo em uma imagem alinhada.
- **Marco 4 — Identificação das respostas (após Etapa 4):** identificar as bolhas, medir seus preenchimentos e determinar quais alternativas foram marcadas.
- **Marco 5 — Integração (após Etapas 5 e 6):** executar o processamento no React Native e retornar as respostas estruturadas em JSON.

---

## Recomendações Importantes

1. **Não estude o OpenCV inteiro:** o foco é compreender e implementar um algoritmo específico de OMR, não dominar toda a biblioteca.
2. **Não pule a matemática da Etapa 4:** não basta encontrar círculos — é necessário medir o conteúdo interno para diferenciar bolhas vazias de preenchidas.
3. **Não comece pelo React Native:** domine primeiro a lógica visualmente em Python + OpenCV antes de portar para TypeScript.
4. **Não confunda demonstração funcional com algoritmo robusto:** teste o algoritmo final com:
   - Fotos com sombras e diferentes condições de iluminação
   - Fotos inclinadas
   - Bolhas parcialmente preenchidas
   - Questões sem resposta e com múltiplas alternativas marcadas
   - Marcas feitas com canetas de intensidades diferentes

### `cv2.imshow` vs `matplotlib`: qual é melhor?

Depende do que está testando no momento — os dois se complementam bem:

- **`cv2.imshow` é melhor para:**
  - Visualização rápida e fluida de imagens grandes.
  - Usar o formato nativo **BGR** do OpenCV sem precisar converter para RGB.
  - Interatividade (pausar entre frames com `cv2.waitKey`, capturar cliques ou criar sliders com `cv2.createTrackbar` para testar limites do Canny/threshold ao vivo).
- **`matplotlib` é melhor para:**
  - Comparar **várias etapas lado a lado** (`plt.subplot`) com títulos, legendas e eixos com as coordenadas em pixels.
  - Salvar comparações em arquivo (`output/resultado.png`) ou rodar sem depender de servidor gráfico (útil no Windows sem X11).
