export type Ponto = { x: number; y: number };

export type Quadrilatero = { cantos: Ponto[]; area: number };

/** Faixa de área, em relação ao de fora, para um quadrilátero interno ser "o quadro". */
const INTERNO_MIN = 0.25;
const INTERNO_MAX = 0.85;

// Um worklet só enxerga worklets declarados acima dele: a ordem aqui importa.

/** Indica se o ponto está dentro de um polígono convexo. */
function contem(poligono: Ponto[], p: Ponto): boolean {
  'worklet';
  let sinal = 0;
  for (let i = 0; i < poligono.length; i++) {
    const a = poligono[i];
    const b = poligono[(i + 1) % poligono.length];
    const lado = Math.sign((b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x));
    if (lado === 0) continue;
    if (sinal !== 0 && lado !== sinal) return false;
    sinal = lado;
  }
  return true;
}

/**
 * Escolhe o maior quadrilátero, a menos que ele contenha outro também grande.
 * Em mesas lisas a própria folha é detectada; o quadro das bolhas é o de dentro.
 * O limite de 85% ignora a borda interna do próprio traço do quadro.
 */
export function escolherQuadro(
  quadrilateros: Quadrilatero[]
): Quadrilatero | null {
  'worklet';
  const ordenados = [...quadrilateros].sort((a, b) => b.area - a.area);
  let atual = ordenados[0] ?? null;
  while (atual != null) {
    const fora: Quadrilatero = atual;
    const dentro = ordenados.find(
      (q) =>
        q.area >= fora.area * INTERNO_MIN &&
        q.area <= fora.area * INTERNO_MAX &&
        q.cantos.every((p) => contem(fora.cantos, p))
    );
    if (dentro == null) break;
    atual = dentro;
  }
  return atual;
}

/**
 * Maior deslocamento entre cantos correspondentes. O OpenCV pode começar o
 * contorno em qualquer vértice, então vale o melhor alinhamento entre as listas.
 */
export function deslocamento(a: Ponto[], b: Ponto[]): number {
  let menor = Infinity;
  for (let inicio = 0; inicio < b.length; inicio++) {
    let maior = 0;
    for (let i = 0; i < a.length; i++) {
      const q = b[(i + inicio) % b.length];
      maior = Math.max(maior, Math.hypot(a[i].x - q.x, a[i].y - q.y));
    }
    menor = Math.min(menor, maior);
  }
  return menor;
}
