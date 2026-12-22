import {
  AdaptiveThresholdTypes,
  ColorConversionCodes,
  ContourApproximationModes,
  DataTypes,
  Mat,
  MatVector,
  OpenCV,
  Rect,
  RetrievalModes,
  Size,
  ThresholdTypes,
} from 'react-native-fast-opencv';
import type { RawPixelData } from 'react-native-nitro-image';
import type { Frame } from 'react-native-vision-camera';

import { escolherQuadro, type Ponto, type Quadrilatero } from './geometria';

/** Área mínima do quadro, em fração da imagem. Descarta grades e caixas menores. */
const AREA_MINIMA = 0.08;

// Objetos do OpenCV vivem na memória nativa: tudo que é criado precisa de release().
type Liberavel = { release(): void };

// Um worklet só enxerga worklets declarados acima dele: a ordem aqui importa.

/**
 * Mesmas etapas e parâmetros do main.py a partir da imagem em cinza, com duas
 * diferenças: RETR_LIST no lugar de RETR_EXTERNAL, para enxergar o quadro
 * mesmo quando a folha também é um contorno, e a área mínima proporcional.
 */
function detectarNoCinza(gray: Mat): Quadrilatero | null {
  'worklet';
  const criados: Liberavel[] = [];
  try {
    const kernel = Size.create(5, 5);
    criados.push(kernel);
    const blurred = Mat.create(0, 0, DataTypes.CV_8U);
    criados.push(blurred);
    const thresh = Mat.create(0, 0, DataTypes.CV_8U);
    criados.push(thresh);
    const contornos = MatVector.create();
    criados.push(contornos);

    OpenCV.GaussianBlur(gray, blurred, kernel, 0);
    OpenCV.adaptiveThreshold(
      blurred,
      thresh,
      255,
      AdaptiveThresholdTypes.ADAPTIVE_THRESH_GAUSSIAN_C,
      ThresholdTypes.THRESH_BINARY_INV,
      41,
      10
    );
    OpenCV.findContours(
      thresh,
      contornos,
      RetrievalModes.RETR_LIST,
      ContourApproximationModes.CHAIN_APPROX_NONE
    );

    const areaMinima = gray.rows * gray.cols * AREA_MINIMA;
    const quadrilateros: Quadrilatero[] = [];
    const total = contornos.length;
    for (let i = 0; i < total; i++) {
      const contorno = contornos.get(i);
      criados.push(contorno);
      if (OpenCV.contourArea(contorno).value < areaMinima) continue;

      const perimetro = OpenCV.arcLength(contorno, true).value;
      const approx = Mat.create(0, 0, DataTypes.CV_32S);
      criados.push(approx);
      OpenCV.approxPolyDP(contorno, approx, 0.02 * perimetro, true);

      // approx tem uma linha por vértice, com 2 canais int32: x e y.
      if (approx.rows === 4 && OpenCV.isContourConvex(approx).value) {
        const { buffer } = approx.toBuffer('int32');
        const cantos: Ponto[] = [];
        for (let v = 0; v < 4; v++) {
          cantos.push({ x: buffer[v * 2], y: buffer[v * 2 + 1] });
        }
        quadrilateros.push({ cantos, area: OpenCV.contourArea(approx).value });
      }
    }
    return escolherQuadro(quadrilateros);
  } finally {
    for (const objeto of criados) objeto.release();
  }
}

/** Analisa um frame ao vivo. Roda na thread da câmera, por isso é um worklet. */
export function detectarNoFrame(frame: Frame): Quadrilatero | null {
  'worklet';
  const criados: Liberavel[] = [];
  try {
    // Em YUV, o plano Y já é a imagem em tons de cinza.
    const planoY = frame.getPlanes()[0];
    const bytes = new Uint8Array(planoY.getPixelBuffer());
    // Cada linha pode ter bytes de sobra no fim, e a última pode vir incompleta.
    const passo = planoY.bytesPerRow;
    const linhas = Math.min(frame.height, Math.floor(bytes.length / passo));

    const comSobra = Mat.createFromBuffer('uint8', linhas, passo, 1, bytes);
    criados.push(comSobra);
    const area = Rect.create(0, 0, frame.width, linhas);
    criados.push(area);
    const gray = Mat.create(0, 0, DataTypes.CV_8U);
    criados.push(gray);
    OpenCV.crop(comSobra, gray, area);

    return detectarNoCinza(gray);
  } finally {
    for (const objeto of criados) objeto.release();
  }
}

/** Analisa a foto final, em RGBA (Android) ou BGRA (iOS). */
export function detectarNaFoto(pixels: RawPixelData): Quadrilatero | null {
  const criados: Liberavel[] = [];
  try {
    const imagem = Mat.createFromBuffer(
      'uint8',
      pixels.height,
      pixels.width,
      4,
      new Uint8Array(pixels.buffer)
    );
    criados.push(imagem);
    const gray = Mat.create(0, 0, DataTypes.CV_8U);
    criados.push(gray);
    OpenCV.cvtColor(imagem, gray, codigoParaCinza(pixels.pixelFormat));

    return detectarNoCinza(gray);
  } finally {
    for (const objeto of criados) objeto.release();
  }
}

function codigoParaCinza(formato: RawPixelData['pixelFormat']) {
  switch (formato) {
    case 'RGBA':
    case 'RGBX':
      return ColorConversionCodes.COLOR_RGBA2GRAY;
    case 'BGRA':
    case 'BGRX':
      return ColorConversionCodes.COLOR_BGRA2GRAY;
    default:
      throw new Error(`Formato de pixel não suportado: ${formato}`);
  }
}
