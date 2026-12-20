# OpenCV OMR Study

Repositório de estudos práticos de **Visão Computacional com OpenCV** aplicados à leitura automática de cartões-resposta / gabaritos (**OMR — Optical Mark Recognition**).

O objetivo é construir o conhecimento de forma progressiva em **Python + OpenCV** — entendendo cada etapa visualmente — até chegar em um algoritmo robusto capaz de identificar alternativas marcadas, vazias e ambíguas, preparando a base para implementação em **TypeScript / React Native**.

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

**Progresso atual:** 9 de 42 etapas concluídas (Iniciante → Intermediário)

### Etapa 1 — Fundamentos de imagens (`5/5`)
- [x] Entender imagens como matrizes de pixels
- [x] Diferenciar RGB, BGR, RGBA e Grayscale
- [x] Entender coordenadas X/Y e linhas/colunas
- [x] Compreender `uint8` e intensidade dos pixels
- [x] Entender `resize` e interpolação

### Etapa 2 — Pré-processamento (`4/6`)
- [x] Entender o que é um kernel
- [x] Compreender Gaussian Blur
- [x] Diferenciar threshold global e adaptativo
- [x] Entender `blockSize` e `C`
- [x] Compreender erosão e dilatação
- [x] Diferenciar `MORPH_OPEN` e `MORPH_CLOSE`

### Etapa 3 — Geometria e perspectiva (`0/7`)
- [x] Entender o conceito de bordas
- [x] Compreender o funcionamento do Canny
- [x] Entender o que são contornos
- [x] Compreender `findContours`
- [ ] Entender aproximação de polígonos
- [ ] Identificar quadriláteros
- [ ] Entender transformação de perspectiva e homografia

### Etapa 4 — Detecção e classificação de bolhas (`0/8`)
- [ ] Entender área e perímetro de um contorno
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
