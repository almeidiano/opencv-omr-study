import {
  AdaptiveThresholdTypes,
  ColorConversionCodes,
  ContourApproximationModes,
  DataTypes,
  Mat,
  MatVector,
  OpenCV,
  RetrievalModes,
  Size,
  ThresholdTypes,
} from 'react-native-fast-opencv';
import type { RawPixelData } from 'react-native-nitro-image';

export type Ponto = { x: number; y: number };

export type Deteccao = {
  /** Os 4 cantos, em pixels da imagem analisada, ou null se nada foi encontrado. */
  cantos: Ponto[] | null;
  area: number;
  totalContornos: number;
};

const AREA_MINIMA = 1000;

/** Mesma sequência de etapas do main.py, na mesma ordem e com os mesmos parâmetros. */
export function detectarQuadrilatero(pixels: RawPixelData): Deteccao {
  // Objetos do OpenCV vivem na memória nativa: tudo que é criado precisa de release().
  const criados: { release(): void }[] = [];
  const usar = <T extends { release(): void }>(objeto: T): T => {
    criados.push(objeto);
    return objeto;
  };

  try {
    const imagem = usar(
      Mat.createFromBuffer(
        'uint8',
        pixels.height,
        pixels.width,
        4,
        new Uint8Array(pixels.buffer)
      )
    );
    const gray = usar(Mat.create(0, 0, DataTypes.CV_8U));
    const blurred = usar(Mat.create(0, 0, DataTypes.CV_8U));
    const thresh = usar(Mat.create(0, 0, DataTypes.CV_8U));

    OpenCV.cvtColor(imagem, gray, codigoParaCinza(pixels.pixelFormat));
    OpenCV.GaussianBlur(gray, blurred, usar(Size.create(5, 5)), 0);
    OpenCV.adaptiveThreshold(
      blurred,
      thresh,
      255,
      AdaptiveThresholdTypes.ADAPTIVE_THRESH_GAUSSIAN_C,
      ThresholdTypes.THRESH_BINARY_INV,
      41,
      10
    );

    const contornos = usar(MatVector.create());
    OpenCV.findContours(
      thresh,
      contornos,
      RetrievalModes.RETR_EXTERNAL,
      ContourApproximationModes.CHAIN_APPROX_NONE
    );

    const totalContornos = contornos.length;
    const candidatos: { contorno: Mat; area: number }[] = [];
    for (let i = 0; i < totalContornos; i++) {
      const contorno = usar(contornos.get(i));
      const area = OpenCV.contourArea(contorno).value;
      if (area >= AREA_MINIMA) candidatos.push({ contorno, area });
    }
    candidatos.sort((a, b) => b.area - a.area);

    for (const { contorno } of candidatos) {
      const perimetro = OpenCV.arcLength(contorno, true).value;
      const approx = usar(Mat.create(0, 0, DataTypes.CV_32S));
      OpenCV.approxPolyDP(contorno, approx, 0.02 * perimetro, true);

      // approx tem uma linha por vértice, com 2 canais int32: x e y.
      if (approx.rows === 4 && OpenCV.isContourConvex(approx).value) {
        const { buffer } = approx.toBuffer('int32');
        const cantos = [0, 1, 2, 3].map((i) => ({
          x: buffer[i * 2],
          y: buffer[i * 2 + 1],
        }));
        return {
          cantos,
          area: OpenCV.contourArea(approx).value,
          totalContornos,
        };
      }
    }

    return { cantos: null, area: 0, totalContornos };
  } finally {
    for (const objeto of criados) objeto.release();
  }
}

/** O Android entrega RGBA e o iOS BGRA (o cv2.imread do Python entrega BGR). */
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
