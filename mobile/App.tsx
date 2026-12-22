import { StatusBar } from 'expo-status-bar';
import { useEffect, useState } from 'react';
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
  CommonResolutions,
  useCameraPermission,
  usePhotoOutput,
} from 'react-native-vision-camera';

import { type Deteccao, detectarQuadrilatero } from './src/detectarQuadrilatero';

/** Lado maior da imagem analisada. Reduzir a foto acelera sem mudar o resultado. */
const LADO_MAXIMO = 1600;

type Resultado = Deteccao & { imagem: Image; tempoMs: number };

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
  const [cameraPronta, setCameraPronta] = useState(false);
  const [processando, setProcessando] = useState(false);
  const [resultado, setResultado] = useState<Resultado | null>(null);
  const [erro, setErro] = useState<string | null>(null);
  const saidaDeFoto = usePhotoOutput({
    targetResolution: CommonResolutions.FHD_4_3,
    containerFormat: 'jpeg',
  });

  async function capturar() {
    setProcessando(true);
    setErro(null);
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
      const pixels = await imagem.toRawPixelDataAsync();

      const inicio = performance.now();
      const deteccao = detectarQuadrilatero(pixels);
      const tempoMs = performance.now() - inicio;

      setResultado({ ...deteccao, imagem, tempoMs });
    } catch (e) {
      console.error(e);
      setErro(e instanceof Error ? e.message : String(e));
    } finally {
      setProcessando(false);
    }
  }

  return (
    <>
      <View style={styles.area}>
        <Camera
          style={StyleSheet.absoluteFill}
          device="back"
          isActive={emPrimeiroPlano && resultado == null}
          outputs={[saidaDeFoto]}
          resizeMode="contain"
          enableNativeTapToFocusGesture
          onStarted={() => {
            setCameraPronta(true);
            setErro(null);
          }}
          onStopped={() => setCameraPronta(false)}
          onError={(e) => {
            console.error(e);
            setErro(e.message);
          }}
        />
        {resultado && <ImagemComContorno resultado={resultado} />}
      </View>

      <View style={styles.painel}>
        <Text style={styles.texto}>{mensagem(resultado, erro)}</Text>
        {processando ? (
          <ActivityIndicator size="large" color="#00ff00" />
        ) : resultado ? (
          <Botao titulo="Nova foto" onPress={() => setResultado(null)} />
        ) : (
          <Botao titulo="Detectar" onPress={capturar} disabled={!cameraPronta} />
        )}
      </View>
    </>
  );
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
        {cantos && (
          <Polygon
            points={cantos.map((p) => `${p.x},${p.y}`).join(' ')}
            fill="rgba(0, 255, 0, 0.15)"
            stroke="#00ff00"
            strokeWidth={6}
          />
        )}
        {cantos?.map((p, i) => (
          <Circle key={i} cx={p.x} cy={p.y} r={12} fill="#ff3b30" />
        ))}
      </Svg>
    </View>
  );
}

function Botao(props: {
  titulo: string;
  onPress: () => void;
  disabled?: boolean;
}) {
  return (
    <Pressable
      accessibilityRole="button"
      disabled={props.disabled}
      onPress={props.onPress}
      style={({ pressed }) => [
        styles.botao,
        (pressed || props.disabled) && styles.botaoApagado,
      ]}
    >
      <Text style={styles.textoBotao}>{props.titulo}</Text>
    </Pressable>
  );
}

function mensagem(resultado: Resultado | null, erro: string | null) {
  // Erros nativos trazem o stack trace inteiro; a primeira linha basta na tela.
  if (erro) return `Erro: ${erro.split('\n')[0]}`;
  if (!resultado) return 'Enquadre o cartão inteiro e toque em Detectar.';
  const rodape = `${resultado.totalContornos} contornos · ${Math.round(resultado.tempoMs)} ms`;
  return resultado.cantos
    ? `Maior quadrilátero: ${Math.round(resultado.area)} px²\n${rodape}`
    : `Nenhum quadrilátero encontrado.\n${rodape}`;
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
