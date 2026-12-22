import { deslocamento, type Ponto } from './geometria';

/** Tempo que o quadro precisa ficar parado para disparar a captura. */
export const TEMPO_ESTAVEL_MS = 800;
/** Quanto cada canto pode se mexer, em fração do lado maior do frame. */
export const TOLERANCIA = 0.025;
/** Falhas de detecção mais curtas que isto não reiniciam a contagem. */
export const FALHA_TOLERADA_MS = 300;

export type Estabilidade = {
  /** Cantos de quando a contagem começou. */
  referencia: Ponto[];
  inicio: number;
  ultimaVez: number;
} | null;

/**
 * O "debounce" do scanner: a contagem reinicia sempre que o quadro se move ou
 * some. Compara com a referência, e não com o frame anterior, para que um
 * movimento lento e contínuo também reinicie.
 */
export function atualizarEstabilidade(
  anterior: Estabilidade,
  cantos: Ponto[] | null,
  agora: number
): Estabilidade {
  if (anterior != null && agora - anterior.ultimaVez > FALHA_TOLERADA_MS) {
    anterior = null;
  }
  if (cantos == null) return anterior;
  if (
    anterior == null ||
    deslocamento(anterior.referencia, cantos) > TOLERANCIA
  ) {
    return { referencia: cantos, inicio: agora, ultimaVez: agora };
  }
  return { ...anterior, ultimaVez: agora };
}

/** De 0 (acabou de aparecer) a 1 (pode capturar). */
export function progresso(estado: Estabilidade): number {
  if (estado == null) return 0;
  return Math.min(1, (estado.ultimaVez - estado.inicio) / TEMPO_ESTAVEL_MS);
}
