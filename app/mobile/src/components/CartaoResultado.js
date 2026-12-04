import { Image, StyleSheet, Text, View } from 'react-native';
import BarraProbabilidade from './BarraProbabilidade';
import { CORES } from '../config';

/** Mostra a categoria detectada pela CNN, a probabilidade, o Grad-CAM e o aviso. */
export default function CartaoResultado({ resultado }) {
  const cor = CORES[resultado.classe] || CORES.azul;
  const pct = Math.round(resultado.probabilidade_covid * 100);
  return (
    <View style={estilos.cartao} testID="cartao-resultado">
      <Text style={estilos.titulo}>Categoria detectada</Text>
      <View style={[estilos.selo, { backgroundColor: cor }]}>
        <Text style={estilos.seloTexto}>{resultado.rotulo}</Text>
      </View>
      <Text style={estilos.prob}>
        Probabilidade de COVID-19: <Text style={{ fontWeight: '700', color: cor }}>{pct}%</Text>
      </Text>
      <BarraProbabilidade probabilidade={resultado.probabilidade_covid} faixa={resultado.faixa_inconclusiva} cor={cor} />
      <Text style={estilos.mensagem}>{resultado.mensagem}</Text>

      {resultado.gradcam_png_base64 ? (
        <View style={{ marginTop: 12 }}>
          <Text style={estilos.titulo}>Onde o modelo olhou (Grad-CAM)</Text>
          <Image
            source={{ uri: `data:image/png;base64,${resultado.gradcam_png_base64}` }}
            style={estilos.mapa}
            accessibilityLabel="Mapa de calor das regiões que mais influenciaram o resultado"
          />
          <Text style={estilos.legenda}>Vermelho: regiões que mais pesaram na decisão.</Text>
        </View>
      ) : null}

      <Text style={estilos.aviso}>{resultado.aviso} Modelo: {resultado.modelo}.</Text>
    </View>
  );
}

const estilos = StyleSheet.create({
  cartao: { backgroundColor: '#fff', borderRadius: 12, padding: 16, marginTop: 16, elevation: 2 },
  titulo: { fontSize: 13, color: CORES.cinza, marginBottom: 6, fontWeight: '600' },
  selo: { alignSelf: 'flex-start', borderRadius: 16, paddingHorizontal: 12, paddingVertical: 6 },
  seloTexto: { color: '#fff', fontWeight: '700', fontSize: 15 },
  prob: { marginTop: 12, fontSize: 15 },
  mensagem: { marginTop: 10, fontSize: 14, lineHeight: 20 },
  mapa: { width: '100%', aspectRatio: 1, borderRadius: 8 },
  legenda: { fontSize: 11, color: CORES.cinza, marginTop: 4, textAlign: 'center' },
  aviso: { fontSize: 12, color: CORES.cinza, fontStyle: 'italic', marginTop: 14, borderTopWidth: 1, borderTopColor: '#eee', paddingTop: 8 },
});
