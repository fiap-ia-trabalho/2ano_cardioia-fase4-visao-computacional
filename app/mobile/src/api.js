import { Platform } from 'react-native';

const TEMPO_LIMITE_MS = 60000;

function comTempoLimite(promessa, ms = TEMPO_LIMITE_MS) {
  return Promise.race([
    promessa,
    new Promise((_, rejeitar) =>
      setTimeout(() => rejeitar(new Error('O servidor demorou para responder.')), ms)
    ),
  ]);
}

/** Verifica se o backend está no ar (GET /api/saude). */
export async function verificarServidor(urlBase) {
  const resp = await comTempoLimite(fetch(`${urlBase}/api/saude`), 8000);
  if (!resp.ok) throw new Error(`Servidor respondeu ${resp.status}`);
  return resp.json();
}

/**
 * Envia a imagem para POST /api/prever e devolve o JSON do assistente:
 * { classe, rotulo, probabilidade_covid, mensagem, faixa_inconclusiva, gradcam_png_base64, aviso, ... }
 */
export async function preverImagem(urlBase, imagem) {
  const form = new FormData();
  const nome = imagem.fileName || 'radiografia.jpg';
  const tipo = imagem.mimeType || 'image/jpeg';

  if (Platform.OS === 'web') {
    // No navegador o FormData precisa de um Blob de verdade.
    const blob = await (await fetch(imagem.uri)).blob();
    form.append('imagem', blob, nome);
  } else {
    // No Android/iOS o React Native aceita { uri, name, type }.
    form.append('imagem', { uri: imagem.uri, name: nome, type: tipo });
  }

  const resp = await comTempoLimite(fetch(`${urlBase}/api/prever`, { method: 'POST', body: form }));
  const dados = await resp.json().catch(() => ({}));
  if (!resp.ok) throw new Error(dados.erro || `Erro ${resp.status} no servidor`);
  return dados;
}
