import { useState } from 'react';
import { ActivityIndicator, Image, Pressable, SafeAreaView, ScrollView, StyleSheet, Text, TextInput, View } from 'react-native';
import { StatusBar } from 'expo-status-bar';
import * as ImagePicker from 'expo-image-picker';

import CartaoResultado from './src/components/CartaoResultado';
import { preverImagem, verificarServidor } from './src/api';
import { CORES, URL_PADRAO } from './src/config';

export default function App() {
  const [urlServidor, setUrlServidor] = useState(URL_PADRAO);
  const [statusServidor, setStatusServidor] = useState(null);
  const [imagem, setImagem] = useState(null);
  const [resultado, setResultado] = useState(null);
  const [carregando, setCarregando] = useState(false);
  const [erro, setErro] = useState(null);

  async function testarConexao() {
    setStatusServidor('testando');
    try {
      const s = await verificarServidor(urlServidor.trim());
      setStatusServidor(`Conectado · modelo ${s.modelo}`);
    } catch (e) {
      setStatusServidor(`Sem conexão: ${e.message}`);
    }
  }

  async function escolher(origem) {
    setErro(null);
    const permissao = origem === 'camera'
      ? await ImagePicker.requestCameraPermissionsAsync()
      : await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!permissao.granted) {
      setErro('Permissão negada. Libere o acesso nas configurações do aparelho.');
      return;
    }
    const opcoes = { mediaTypes: ['images'], quality: 0.9 };
    const r = origem === 'camera'
      ? await ImagePicker.launchCameraAsync(opcoes)
      : await ImagePicker.launchImageLibraryAsync(opcoes);
    if (!r.canceled) {
      setImagem(r.assets[0]);
      setResultado(null);
    }
  }

  async function analisar() {
    if (!imagem) return;
    setCarregando(true); setErro(null); setResultado(null);
    try {
      setResultado(await preverImagem(urlServidor.trim(), imagem));
    } catch (e) {
      setErro(`Não foi possível analisar: ${e.message}. Confira o endereço do servidor.`);
    } finally {
      setCarregando(false);
    }
  }

  return (
    <SafeAreaView style={estilos.tela}>
      <StatusBar style="light" />
      <View style={estilos.cabecalho}>
        <Text style={estilos.marca}>CardioIA</Text>
        <Text style={estilos.subtitulo}>Assistente Cardiológico Virtual · Visão Computacional</Text>
      </View>

      <ScrollView contentContainerStyle={estilos.conteudo}>
        <View style={estilos.cartao}>
          <Text style={estilos.rotulo}>Servidor (backend Flask)</Text>
          <View style={estilos.linha}>
            <TextInput
              style={estilos.entrada}
              value={urlServidor}
              onChangeText={setUrlServidor}
              autoCapitalize="none"
              autoCorrect={false}
              keyboardType="url"
              accessibilityLabel="Endereço do servidor"
            />
            <Pressable style={estilos.botaoSecundario} onPress={testarConexao}>
              <Text style={estilos.botaoSecundarioTexto}>Testar</Text>
            </Pressable>
          </View>
          {statusServidor ? <Text style={estilos.status}>{statusServidor === 'testando' ? 'Testando...' : statusServidor}</Text> : null}
        </View>

        <View style={estilos.cartao}>
          <Text style={estilos.rotulo}>1. Escolha a radiografia de tórax</Text>
          <View style={estilos.linha}>
            <Pressable style={[estilos.botao, { flex: 1 }]} onPress={() => escolher('galeria')} testID="botao-galeria">
              <Text style={estilos.botaoTexto}>Galeria</Text>
            </Pressable>
            <Pressable style={[estilos.botao, { flex: 1 }]} onPress={() => escolher('camera')}>
              <Text style={estilos.botaoTexto}>Câmera</Text>
            </Pressable>
          </View>
          {imagem ? <Image source={{ uri: imagem.uri }} style={estilos.previa} accessibilityLabel="Radiografia escolhida" /> : (
            <Text style={estilos.dica}>Nenhuma imagem escolhida. Use uma radiografia frontal (PA ou AP).</Text>
          )}

          <Text style={[estilos.rotulo, { marginTop: 14 }]}>2. Envie para análise</Text>
          <Pressable
            style={[estilos.botao, estilos.botaoPrincipal, !imagem && { opacity: 0.4 }]}
            onPress={analisar}
            disabled={!imagem || carregando}
            testID="botao-analisar"
          >
            {carregando ? <ActivityIndicator color="#fff" /> : <Text style={estilos.botaoTexto}>Analisar radiografia</Text>}
          </Pressable>
        </View>

        {erro ? <Text style={estilos.erro}>{erro}</Text> : null}
        {resultado ? <CartaoResultado resultado={resultado} /> : null}

        <Text style={estilos.rodape}>Protótipo acadêmico (FIAP · Fase 4). Não use para diagnóstico.</Text>
      </ScrollView>
    </SafeAreaView>
  );
}

const estilos = StyleSheet.create({
  tela: { flex: 1, backgroundColor: CORES.fundo },
  cabecalho: { backgroundColor: CORES.azul, paddingTop: 36, paddingBottom: 14, paddingHorizontal: 18 },
  marca: { color: '#fff', fontSize: 22, fontWeight: '800' },
  subtitulo: { color: '#d6e2ee', fontSize: 13, marginTop: 2 },
  conteudo: { padding: 16, paddingBottom: 40 },
  cartao: { backgroundColor: '#fff', borderRadius: 12, padding: 16, marginBottom: 12, elevation: 2 },
  rotulo: { fontSize: 14, fontWeight: '700', color: CORES.azul, marginBottom: 8 },
  linha: { flexDirection: 'row', gap: 8, alignItems: 'center' },
  entrada: { flex: 1, borderWidth: 1, borderColor: '#cfd8e3', borderRadius: 8, paddingHorizontal: 10, paddingVertical: 8, fontSize: 14 },
  status: { marginTop: 6, fontSize: 12, color: CORES.cinza },
  botao: { backgroundColor: CORES.azul, borderRadius: 8, paddingVertical: 12, alignItems: 'center' },
  botaoPrincipal: { marginTop: 4 },
  botaoTexto: { color: '#fff', fontWeight: '700', fontSize: 15 },
  botaoSecundario: { borderWidth: 1, borderColor: CORES.azul, borderRadius: 8, paddingVertical: 8, paddingHorizontal: 14 },
  botaoSecundarioTexto: { color: CORES.azul, fontWeight: '700' },
  previa: { width: '100%', aspectRatio: 1, borderRadius: 8, marginTop: 12, backgroundColor: '#000', resizeMode: 'contain' },
  dica: { marginTop: 10, color: CORES.cinza, fontSize: 13 },
  erro: { backgroundColor: '#fdecea', color: '#922b21', padding: 12, borderRadius: 8 },
  rodape: { textAlign: 'center', color: CORES.cinza, fontSize: 12, marginTop: 20 },
});
