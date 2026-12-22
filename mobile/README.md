# Quadrilátero OMR (mobile)

App Expo que escaneia um cartão-resposta como um leitor de QR code: encontra sozinho o quadro que envolve as bolhas e captura quando ele fica parado. Usa o algoritmo da versão do `main.py` que detecta quadriláteros (ainda não mesclada na `main`).

## Como funciona

1. Até 10 frames por segundo são analisados na thread da câmera (worklet).
2. O contorno aparece em amarelo e vai se preenchendo enquanto o quadro está parado.
3. Após 800 ms estável, o app tira uma foto em resolução maior e localiza o quadro nela.

| Arquivo | Papel |
| :--- | :--- |
| `App.tsx` | Telas, câmera e captura. |
| `src/useDetectorAoVivo.ts` | Liga os frames da câmera à detecção. |
| `src/detectarQuadrilatero.ts` | OpenCV: detecção no frame e na foto. |
| `src/geometria.ts` | Escolha do quadro certo entre os candidatos. |
| `src/estabilidade.ts` | O "debounce": decide quando capturar. |

Para ajustar o comportamento: `TEMPO_ESTAVEL_MS` e `TOLERANCIA` em `estabilidade.ts`, e `AREA_MINIMA` em `detectarQuadrilatero.ts`.

Diferenças em relação ao Python: usa `RETR_LIST` no lugar de `RETR_EXTERNAL` e, se o maior quadrilátero contiver outro também grande, escolhe o de dentro. Sem isso, em mesas lisas e escuras a folha inteira seria escolhida no lugar do quadro.

## Executar no Android

Usa módulos nativos, então **não funciona no Expo Go**. Requer Node, JDK 17, Android SDK e a depuração USB ativada no celular.

```powershell
cd mobile
npm install
adb devices              # o celular deve aparecer como "device"
npm run android          # desenvolvimento, com o Metro rodando no PC
npm run android:release  # versão que funciona sem o PC
```

A pasta `android/` é gerada pelo Expo e não vai para o Git. Altere configurações nativas no `app.json`.
