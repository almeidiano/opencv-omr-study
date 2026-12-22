# Quadrilátero OMR (mobile)

App Expo que fotografa um cartão-resposta e destaca o maior quadrilátero, com o mesmo algoritmo da versão do `main.py` que detecta quadriláteros (ainda não mesclada na `main`).

- `App.tsx`: permissão, câmera, captura e desenho do contorno.
- `src/detectarQuadrilatero.ts`: porte do `main.py` para `react-native-fast-opencv`.

A foto é reduzida para no máximo 1600 px e analisada na thread JS, sem worklets.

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
