import { StyleSheet, Text, View } from 'react-native';
import { CORES } from '../config';

/** Barra de 0 a 100% com a zona inconclusiva destacada. */
export default function BarraProbabilidade({ probabilidade, faixa, cor }) {
  const [ini, fim] = faixa || [0.35, 0.65];
  return (
    <View accessible accessibilityLabel={`Probabilidade de COVID-19: ${Math.round(probabilidade * 100)} por cento`}>
      <View style={estilos.trilho}>
        <View style={[estilos.zona, { left: `${ini * 100}%`, width: `${(fim - ini) * 100}%` }]} />
        <View style={[estilos.valor, { width: `${probabilidade * 100}%`, backgroundColor: cor }]} />
      </View>
      <View style={estilos.escala}>
        <Text style={estilos.legenda}>0%</Text>
        <Text style={estilos.legenda}>zona inconclusiva</Text>
        <Text style={estilos.legenda}>100%</Text>
      </View>
    </View>
  );
}

const estilos = StyleSheet.create({
  trilho: { height: 20, borderRadius: 10, backgroundColor: '#ecf0f1', overflow: 'hidden', marginTop: 8 },
  valor: { height: '100%', borderRadius: 10 },
  zona: { position: 'absolute', top: 0, bottom: 0, backgroundColor: 'rgba(214,137,16,0.25)' },
  escala: { flexDirection: 'row', justifyContent: 'space-between', marginTop: 2 },
  legenda: { fontSize: 11, color: CORES.cinza },
});
