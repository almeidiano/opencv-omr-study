import { StatusBar } from 'expo-status-bar';
import { useEffect, useRef, useState } from 'react';
import {
  ActivityIndicator,
  AppState,
  Linking,
  Pressable,
  StyleSheet,
  Text,
  View,
} from 'react-native';
import { type Image, NativeNitroImage } from 'react-native-nitro-image';
import { SafeAreaProvider, SafeAreaView } from 'react-native-safe-area-context';
import Svg, { Circle, Polygon } from 'react-native-svg';
import {
  Camera,
  type CameraRef,
  CommonResolutions,
  useCameraPermission,
  usePhotoOutput,
} from 'react-native-vision-camera';

import { detectarNaFoto } from './src/detectarQuadrilatero';
import {
  atualizarEstabilidade,
  type Estabilidade,
  progresso,
} from './src/estabilidade';
import type { Ponto, Quadrilatero } from './src/geometria';
import { type DeteccaoAoVivo, useDetectorAoVivo } from './src/useDetectorAoVivo';

/** Lado maior da imagem analisada. Reduzir a foto acelera sem mudar o resultado. */
const LADO_MAXIMO = 1600;

type Resultado = Quadrilatero & { imagem: Image };

/** Quadro visto agora no preview, em coordenadas da tela. */
type Mira = { cantos: Ponto[]; progresso: number };

export default function App() {
  const { hasPermission, canRequestPermission, requestPermission } =
    useCameraPermission();

  return (
    <SafeAreaProvider>
      <StatusBar style="light" />
      <SafeAreaView style={styles.tela}>
        {hasPermission ? (
          <Scanner />
        ) : (
          <View style={styles.centro}>
            <Text style={styles.texto}>
              O app precisa da câmera para fotografar o cartão.
            </Text>
            <Botao
              titulo={canRequestPermission ? 'Permitir câmera' : 'Abrir configurações'}
              onPress={() => {
                if (canRequestPermission) requestPermission().catch(console.error);
                else Linking.openSettings();
              }}
            />
          </View>
        )}
      </SafeAreaView>
    </SafeAreaProvider>
  );
}

function Scanner() {
  const emPrimeiroPlano = useEmPrimeiroPlano();
  const camera = useRef<CameraRef>(null);
  const estabilidade = useRef<Estabilidade>(null);
  // Ref, e não estado: precisa valer já para o próximo frame, antes do render.
  const ocupado = useRef(false);
  const [mira, setMira] = useState<Mira | null>(null);
  const [capturando, setCapturando] = useState(false);
  const [resultado, setResultado] = useState<Resultado | null>(null);
  const [erro, setErro] = useState<string | null>(null);

  const saidaDeFoto = usePhotoOutput({
    targetResolution: CommonResolutions.FHD_4_3,
    containerFormat: 'jpeg',
  });
  const saidaDeFrames = useDetectorAoVivo(aoAnalisarFrame);

  function aoAnalisarFrame(deteccao: DeteccaoAoVivo | null, instante: number) {
    if (ocupado.current) return;
    estabilidade.current = atualizarEstabilidade(
      estabilidade.current,
      deteccao?.normalizados ?? null,
      instante
    );
    const atual = progresso(estabilidade.current);
    if (deteccao != null) {
      const cantos = paraATela(camera.current, deteccao.naCamera);
      setMira(cantos && { cantos, progresso: atual });
    } else if (estabilidade.current == null) {
      setMira(null);
    }
    if (atual >= 1) capturar();
  }

  /** Tira a foto em resolução maior e localiza o quadro nela. */
  async function capturar() {
    ocupado.current = true;
    setCapturando(true);
    setErro(null);
    let encontrou = false;
    try {
      const foto = await saidaDeFoto.capturePhoto({}, {});
      const original = await foto.toImageAsync();
      foto.dispose();

      const escala = Math.min(
        1,
        LADO_MAXIMO / Math.max(original.width, original.height)
      );
      const imagem = await original.resizeAsync(
        Math.round(original.width * escala),
        Math.round(original.height * escala)
      );
      const quadro = detectarNaFoto(await imagem.toRawPixelDataAsync());
      if (quadro != null) {
        encontrou = true;
        setResultado({ ...quadro, imagem });
      }
    } catch (e) {
      console.error(e);
      setErro(e instanceof Error ? e.message : String(e));
    } finally {
      setCapturando(false);
      // Se a foto saiu sem o quadro (tremida, por exemplo), segue escaneando.
      if (!encontrou) recomecar();
    }
  }

  function recomecar() {
    estabilidade.current = null;
    setMira(null);
    setResultado(null);
    ocupado.current = false;
  }

  return (
    <>
      <View style={styles.area}>
        <Camera
          ref={camera}
          style={StyleSheet.absoluteFill}
          device="back"
          isActive={emPrimeiroPlano && resultado == null}
          outputs={[saidaDeFoto, saidaDeFrames]}
          resizeMode="contain"
          enableNativeTapToFocusGesture
          onStarted={() => setErro(null)}
          onError={(e) => {
            console.error(e);
            setErro(e.message);
          }}
        />
        {mira && !resultado && <Contorno {...mira} />}
        {resultado && <ImagemComContorno resultado={resultado} />}
      </View>

      <View style={styles.painel}>
        <Text style={styles.texto}>
          {mensagem({ resultado, erro, capturando, mira })}
        </Text>
        {capturando && <ActivityIndicator size="large" color="#00ff00" />}
        {resultado && <Botao titulo="Escanear novamente" onPress={recomecar} />}
      </View>
    </>
  );
}

/** O contorno passa de amarelo a verde quando a captura está para acontecer. */
function Contorno({ cantos, progresso }: Mira) {
  return (
    <Svg style={StyleSheet.absoluteFill} pointerEvents="none">
      <Polygon
        points={paraSvg(cantos)}
        fill={`rgba(0, 255, 0, ${0.3 * progresso})`}
        stroke={progresso >= 1 ? '#00ff00' : '#ffd600'}
        strokeWidth={3}
      />
    </Svg>
  );
}

function paraATela(camera: CameraRef | null, cantos: Ponto[]) {
  try {
    return camera && cantos.map((p) => camera.convertCameraPointToViewPoint(p));
  } catch {
    // O preview ainda não está pronto nos primeiros frames.
    return null;
  }
}

function paraSvg(cantos: Ponto[]) {
  return cantos.map((p) => `${p.x},${p.y}`).join(' ');
}

function ImagemComContorno({ resultado }: { resultado: Resultado }) {
  const { imagem, cantos } = resultado;
  return (
    <View style={[StyleSheet.absoluteFill, styles.fundo]}>
      <NativeNitroImage
        image={imagem}
        resizeMode="contain"
        style={StyleSheet.absoluteFill}
      />
      {/* O viewBox do tamanho da imagem + "meet" equivale ao "contain" acima,
          então os cantos podem ser desenhados direto em pixels da imagem. */}
      <Svg
        style={StyleSheet.absoluteFill}
        viewBox={`0 0 ${imagem.width} ${imagem.height}`}
        preserveAspectRatio="xMidYMid meet"
      >
        <Polygon
          points={paraSvg(cantos)}
          fill="rgba(0, 255, 0, 0.15)"
          stroke="#00ff00"
          strokeWidth={6}
        />
        {cantos.map((p, i) => (
          <Circle key={i} cx={p.x} cy={p.y} r={12} fill="#ff3b30" />
        ))}
      </Svg>
    </View>
  );
}

function Botao(props: { titulo: string; onPress: () => void }) {
  return (
    <Pressable
      accessibilityRole="button"
      onPress={props.onPress}
      style={({ pressed }) => [styles.botao, pressed && styles.botaoApagado]}
    >
      <Text style={styles.textoBotao}>{props.titulo}</Text>
    </Pressable>
  );
}

function mensagem(estado: {
  resultado: Resultado | null;
  erro: string | null;
  capturando: boolean;
  mira: Mira | null;
}) {
  // Erros nativos trazem o stack trace inteiro; a primeira linha basta na tela.
  if (estado.erro) return `Erro: ${estado.erro.split('\n')[0]}`;
  if (estado.resultado) return 'Quadro das respostas identificado.';
  if (estado.capturando) return 'Capturando…';
  if (estado.mira) return 'Quadro encontrado. Mantenha o celular parado…';
  return 'Aponte a câmera para o quadro das respostas.';
}

/** Libera a câmera quando o app vai para segundo plano. */
function useEmPrimeiroPlano() {
  const [ativo, setAtivo] = useState(AppState.currentState !== 'background');
  useEffect(() => {
    const inscricao = AppState.addEventListener('change', (estado) =>
      setAtivo(estado === 'active')
    );
    return () => inscricao.remove();
  }, []);
  return ativo;
}

const styles = StyleSheet.create({
  tela: { flex: 1, backgroundColor: '#000' },
  centro: { flex: 1, justifyContent: 'center', padding: 24, gap: 16 },
  area: { flex: 1 },
  fundo: { backgroundColor: '#000' },
  painel: { padding: 16, gap: 12, minHeight: 132, justifyContent: 'center' },
  texto: { color: '#fff', fontSize: 16, textAlign: 'center' },
  botao: {
    backgroundColor: '#00c853',
    borderRadius: 12,
    paddingVertical: 14,
    alignItems: 'center',
  },
  botaoApagado: { opacity: 0.5 },
  textoBotao: { color: '#000', fontSize: 18, fontWeight: '600' },
});
