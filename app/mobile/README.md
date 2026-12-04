# CardioIA Visão · app mobile (React Native + Expo)

Tela única com: endereço do servidor e teste de conexão, escolha da radiografia (galeria ou câmera), envio para o backend Flask e exibição da **categoria detectada pela CNN**, da probabilidade com zona inconclusiva, do mapa Grad-CAM e do aviso clínico.

```
app/mobile/
├── App.js                         # tela principal e estado
├── app.json                       # nome, ícones e permissões (câmera e galeria)
└── src/
    ├── api.js                     # chamadas GET /api/saude e POST /api/prever (multipart)
    ├── config.js                  # endereço padrão do servidor e cores
    └── components/
        ├── CartaoResultado.js     # categoria, probabilidade, Grad-CAM, aviso
        └── BarraProbabilidade.js  # barra 0 a 100% com a zona inconclusiva
```

## Como rodar

1. Na raiz do repositório, suba o backend: `python app/backend/app.py` (porta 5000).
2. Descubra o IP do computador na rede (`ipconfig` no Windows, `ifconfig` no Mac/Linux).
3. Aqui em `app/mobile`: `npm install` e `npx expo start`.
4. No celular (mesma rede Wi-Fi), abra o **Expo Go** (SDK 58) e leia o QR code.
5. No app, troque o endereço para `http://SEU_IP:5000`, toque em **Testar** e depois escolha a imagem.

No emulador Android use `http://10.0.2.2:5000`. Para testar no navegador: `npx expo start --web` com o backend em `http://localhost:5000`.

Verificado: o projeto compila para Android e web com `npx expo export` (Expo SDK 58, React Native 0.88).
