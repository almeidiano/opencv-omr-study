import { useCallback, useRef } from 'react';
import { type Frame, useFrameOutput } from 'react-native-vision-camera';
import { createSynchronizable, scheduleOnRN } from 'react-native-worklets';

import { detectarNoFrame } from './detectarQuadrilatero';
import type { Ponto } from './geometria';

/** Intervalo mínimo entre análises: 10 por segundo bastam e poupam bateria. */
const INTERVALO_MS = 100;

export type DeteccaoAoVivo = {
  /** Cantos divididos pelo lado maior do frame, para medir movimento. */
  normalizados: Ponto[];
  /** Cantos nas coordenadas da câmera, para desenhar sobre o preview. */
  naCamera: Ponto[];
};

const ultimaAnalise = createSynchronizable(0);

/** Saída da câmera que chama `aoAnalisar` a cada frame analisado, na thread JS. */
export function useDetectorAoVivo(
  aoAnalisar: (deteccao: DeteccaoAoVivo | null, instante: number) => void
) {
  // A ref mantém o worklet estável mesmo que o callback mude a cada render.
  const callback = useRef(aoAnalisar);
  callback.current = aoAnalisar;
  const entregar = useCallback(
    (deteccao: DeteccaoAoVivo | null, instante: number) =>
      callback.current(deteccao, instante),
    []
  );

  const onFrame = useCallback(
    (frame: Frame) => {
      'worklet';
      try {
        const agora = Date.now();
        if (agora - ultimaAnalise.getBlocking() < INTERVALO_MS) return;
        ultimaAnalise.setBlocking(agora);

        const quadro = detectarNoFrame(frame);
        if (quadro == null) {
          scheduleOnRN(entregar, null, agora);
          return;
        }
        const lado = Math.max(frame.width, frame.height);
        scheduleOnRN(
          entregar,
          {
            normalizados: quadro.cantos.map((p) => ({
              x: p.x / lado,
              y: p.y / lado,
            })),
            naCamera: quadro.cantos.map((p) =>
              frame.convertFramePointToCameraPoint(p)
            ),
          },
          agora
        );
      } finally {
        // Sem o dispose a câmera para de entregar frames.
        frame.dispose();
      }
    },
    [entregar]
  );

  return useFrameOutput({
    targetResolution: { width: 960, height: 1280 },
    pixelFormat: 'yuv',
    onFrame,
    onFrameDropped: ignorar,
  });
}

/** Perder frames é esperado: só interessa o mais recente. */
function ignorar() {}
