# Roteiro do vídeo (até 3 minutos): Ir Além 2, app mobile

**Objetivo do vídeo:** mostrar a interação com o app React Native: escolher uma radiografia, enviar ao backend Flask com o modelo treinado e ver a categoria detectada pela CNN.

**Publicação:** YouTube como **não listado**. Colar o link no README (seção "Vídeo de demonstração").

**Preparação (antes de gravar):**

1. No computador: `python app/backend/app.py` e anotar o IP da rede (`ipconfig` no Windows).
2. No celular: Expo Go aberto, mesma rede Wi-Fi, `npx expo start` em `app/mobile` e QR code lido.
3. Deixar na galeria do celular 3 imagens de **teste** (ver `data/processed/teste/`): uma COVID, uma não COVID e, se houver, uma que caia na zona inconclusiva.
4. Gravar a tela do celular (gravador nativo) e o rosto/voz de quem apresenta, se o grupo quiser.

| Tempo | Tela | Fala (sugestão) | Quem |
|---|---|---|---|
| 0:00 a 0:15 | Tela inicial do app | "Este é o CardioIA Visão, protótipo do Assistente Cardiológico Virtual da Fase 4. Ele classifica radiografias de tórax com a CNN que treinamos." | Rafaela |
| 0:15 a 0:35 | Terminal com o Flask rodando; no app, botão **Testar** mostrando "Conectado" | "O app conversa com um backend em Flask, que carrega o modelo treinado e aplica o mesmo pré-processamento do treino." | Rafaela |
| 0:35 a 1:15 | **Galeria** → imagem COVID → **Analisar** → resultado | "Escolhemos uma radiografia de um paciente que o modelo nunca viu. A categoria aparece no selo, com a probabilidade e a barra. O mapa de calor mostra onde a rede olhou." | Iraci |
| 1:15 a 1:50 | Mesma sequência com imagem não COVID | "Agora um caso de outra pneumonia. O app mostra a categoria e a mensagem de orientação, sempre lembrando que a decisão é do médico." | Fernando |
| 1:50 a 2:15 | Caso inconclusivo (ou mostrar a zona laranja da barra) | "Quando a probabilidade fica perto do limiar, o assistente se declara inconclusivo em vez de arriscar." | Maria Luisa |
| 2:15 a 2:40 | VS Code: `App.js`, `src/api.js`, `app/backend/app.py` | "O código está organizado em componentes; a chamada à API fica em `api.js` e envia a imagem por multipart para `/api/prever`." | Rafaela |
| 2:40 a 3:00 | README no GitHub | "Métricas, análise de vieses e instruções estão no repositório. Obrigado!" | Cauan |

**Dicas:** falar devagar, sem ler; cortar tempos de espera na edição; conferir que o vídeo fica **abaixo de 3:00**.
