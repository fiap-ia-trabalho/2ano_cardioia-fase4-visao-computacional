# FIAP - Faculdade de Informática e Administração Paulista

<p align="center">
<a href= "https://www.fiap.com.br/"><img src="assets/logo-fiap.png" alt="FIAP - Faculdade de Informática e Admnistração Paulista" border="0" width=40% height=40%></a>
</p>

<br>

# CardioIA · Fase 4: Visão Computacional na Clínica (Assistente Cardiológico Virtual)

## Nome do grupo

[PREENCHER: nome do grupo]

## 👨‍🎓 Integrantes: 
- <a href="https://www.linkedin.com/in/cauanotto">Cauan Otto Rodrigues Sousa (RM567940)</a>
- <a href="https://www.linkedin.com/in/fernando-gurgel-75aa8369">Fernando A. Gurgel (RM567606)</a>
- <a href="https://www.linkedin.com/in/iraci-souza-bab42034">Iraci Monteiro Souza (RM567544)</a> 
- <a href="https://www.linkedin.com/in/malu-rodrigues-bb756b271">Maria Luisa Rodrigues Nascimento (RM567659)</a> 
- <a href="https://www.linkedin.com/in/rafaela-torres222">Rafaela Torres Martins (RM567735)</a>

## 👩‍🏫 Professores:
### Tutor(a) 
- Leonardo Ruiz Orabona
### Coordenador(a)
- <a href="https://www.linkedin.com/in/andregodoichiovato/">André Godoi</a>


## 📜 Descrição

> **Aviso:** projeto acadêmico. O modelo não foi validado clinicamente e não deve ser usado para diagnóstico ou decisão médica.

Depois de estruturar o monitoramento contínuo na Fase 3, a CardioIA passa a analisar **imagens médicas**. Nesta fase construímos um protótipo de **Assistente Cardiológico Virtual** que recebe uma radiografia de tórax, aplica um pipeline de pré-processamento, classifica a imagem com redes neurais convolucionais e apresenta o resultado de forma simples, com nível de confiança e mapa de calor mostrando onde a rede olhou. A radiografia de tórax é o exame de imagem mais pedido no pronto-socorro de cardiologia, porque dispneia e dor torácica podem ter causa cardíaca ou pulmonar.

**Dados.** Usamos o *COVID-19 Image Data Collection* (Cohen et al., 2020), dataset público com identificador de paciente, sexo, idade e licença por imagem, fixado por commit. Selecionamos 698 radiografias frontais de **424 pacientes** e 40 países, com duas classes: `covid` (478) e `nao_covid` (220, outras pneumonias, tuberculose ou sem achado). A escolha responde ao feedback da Fase 1, em que nossas imagens vinham de um único indivíduo.

**Parte 1, pré-processamento.** Controle de qualidade (formatos, modos de cor, tamanhos e duplicatas por hash perceptual), conversão para cinza 8 bits, redimensionamento para 224 × 224 **preservando a proporção** do tórax, equalização CLAHE e divisão 70/15/15 **por paciente e por grupo de duplicatas**. Encontramos 14 radiografias repetidas com pacientes diferentes, que uma divisão só por paciente não pegaria. Uma divisão ingênua, imagem a imagem, colocaria 66% das imagens de teste com um "irmão" no treino.

**Parte 2, classificação.** Comparamos uma **CNN treinada do zero** com **Transfer Learning na VGG16** (cabeça nova e depois ajuste fino do bloco 5), com pesos de classe, aumento de dados sem espelhamento (que inverteria o coração) e parada antecipada. Avaliamos com acurácia, precisão, recall, F1, especificidade, AUC e matriz de confusão, intervalos de confiança e validação cruzada por paciente. A VGG16 foi melhor em todas as avaliações (AUC 0,76 contra 0,61 na validação cruzada).

**Protótipo.** O mesmo modelo é apresentado em três formas: painel interativo no Colab, página web e API em **Flask**, e app **React Native** (Ir Além 2). Todos mostram a categoria, a probabilidade, a faixa "inconclusivo" (0,35 a 0,65), o Grad-CAM e o aviso de que a decisão é do médico.

**Ética e fairness (Ir Além 1).** Medimos que, sem olhar nenhum pixel, país, site de origem e incidência preveem a classe com AUC 0,91. O Grad-CAM mostrou a rede olhando para letras de marcação nos falsos positivos. Calculamos paridade demográfica, impacto desigual, igualdade de oportunidade e chances equalizadas por sexo, idade e incidência, testamos limiares por grupo e propusemos mitigações.

## 🎥 Vídeo de demonstração (Ir Além 2)

▶️ **[PREENCHER: link do YouTube não listado, até 3 minutos]**

Roteiro cronometrado, com quem fala em cada trecho: [`docs/roteiro_video.md`](docs/roteiro_video.md).

## ✅ Onde está cada critério de avaliação

| Critério | Pontos | Onde está |
|---|---|---|
| Pipeline de pré-processamento implementado | 3 | [`notebooks/01_preprocessamento.ipynb`](notebooks/01_preprocessamento.ipynb), [`src/preprocessamento.py`](src/preprocessamento.py), relatório [`docs/relatorio_parte1_preprocessamento.pdf`](docs/relatorio_parte1_preprocessamento.pdf) |
| Treinamento e avaliação de CNN do zero | 2 | [`notebooks/02_cnn_classificacao.ipynb`](notebooks/02_cnn_classificacao.ipynb) (seções 3 e 6), [`notebooks/02b_validacao_cruzada.ipynb`](notebooks/02b_validacao_cruzada.ipynb) |
| Implementação de Transfer Learning funcional | 2 | notebook 02 (seções 4 e 6, VGG16) e notebook 02b |
| Apresentação dos resultados em protótipo simples | 2 | notebook 02 (seção 8, painel interativo) e [`app/backend/`](app/backend/) (Flask) |
| Documentação clara | 1 | este README, [`docs/relatorio_tecnico_completo.md`](docs/relatorio_tecnico_completo.md), relatórios em PDF e notebooks salvos com saídas |
| Trabalho em equipe (extra) | 1 | 5 integrantes; divisão de tarefas abaixo |
| Ir Além 1: ética e fairness | | [`notebooks/03_fairness_vieses.ipynb`](notebooks/03_fairness_vieses.ipynb), [`docs/relatorio_ir_alem_1_etica_fairness.pdf`](docs/relatorio_ir_alem_1_etica_fairness.pdf) |
| Ir Além 2: app mobile | | [`app/mobile/`](app/mobile/) (React Native), [`app/backend/`](app/backend/) (Flask), vídeo acima |
| Prints das métricas | | [`reports/figuras/`](reports/figuras/) e seção de resultados abaixo |

**Divisão de tarefas:** Cauan (Parte 1: pipeline e relatório), Fernando (CNN do zero e validação cruzada), Iraci (Transfer Learning, protótipo interativo e documentação), Maria Luisa (Ir Além 1: vieses e fairness), Rafaela (Ir Além 2: Flask, app e vídeo). Todos revisaram notebooks e relatórios antes da entrega.

## 📊 Principais resultados

| | CNN do zero | VGG16 (Transfer Learning) |
|---|---|---|
| AUC na validação | 0,70 | **0,77** (modelo escolhido) |
| AUC no teste (100 imagens, 59 pacientes) | 0,42 | 0,57 |
| AUC na validação cruzada por paciente (5 folds × 2) | 0,61 ± 0,09 | **0,76 ± 0,06** |
| Baseline só com metadados, sem pixel | 0,91 ± 0,04 | |

O teste de 100 imagens caiu desfavorável (intervalo de 95% da VGG16 de 0,41 a 0,76); por isso a validação cruzada é a estimativa principal, e não trocamos o teste para melhorar o número. O baseline de metadados mostra que a origem da imagem "entrega" o rótulo, o principal achado ético do trabalho. Análise completa em [`docs/relatorio_tecnico_completo.md`](docs/relatorio_tecnico_completo.md).

![Métricas no teste](reports/figuras/02_tabela_metricas_teste.png)

![Matrizes de confusão e ROC](reports/figuras/02_matrizes_confusao_roc.png)

| Protótipo web (Flask) | App mobile (React Native) |
|---|---|
| ![Flask](reports/figuras/04_prototipo_flask.png) | ![App](reports/figuras/04_app_mobile_2_resultado.png) |


## 📁 Estrutura de pastas

Dentre os arquivos e pastas presentes na raiz do projeto, definem-se:

- <b>app</b>: protótipos de apresentação. Em `app/backend`, o servidor Flask (página web e API `/api/prever`); em `app/mobile`, o app React Native com Expo (Ir Além 2).

- <b>assets</b>: aqui estão os arquivos relacionados a elementos não-estruturados deste repositório, como imagens (logo da FIAP).

- <b>data</b>: `manifest.csv`, com uma linha por imagem (conjunto, classe, paciente, sexo, idade, hash SHA-256, licença, DOI e URL). As imagens não são versionadas: o notebook 01 baixa o dataset e regenera tudo, porque várias licenças (CC BY-NC-SA, CC BY-NC-ND) restringem a redistribuição.

- <b>docs</b>: documentos da atividade: relatório da Parte 1 e relatório do Ir Além 1 (Markdown e PDF, 2 páginas cada), relatório técnico completo e roteiro do vídeo.

- <b>models</b>: modelos treinados (`cnn_do_zero.keras`, `vgg16_transfer.keras`) e `metadados_modelo.json` com limiar, zona inconclusiva, métricas e versão do dataset.

- <b>notebooks</b>: notebooks do Google Colab, todos salvos com as saídas: 01 (Parte 1), 02 (Parte 2 e protótipo interativo), 02b (validação cruzada) e 03 (Ir Além 1).

- <b>reports</b>: prints das métricas, curvas de treino, Grad-CAM e telas dos protótipos em `figuras/`, e tabelas de métricas em CSV.

- <b>src</b>: código-fonte reaproveitado: `preprocessamento.py` (pipeline único, usado pelos notebooks e pelo Flask), `modelagem.py` (CNNs, Grad-CAM e métricas) e `assistente.py` (lógica do assistente).

- <b>requirements.txt</b>: bibliotecas Python necessárias.

- <b>README.md</b>: arquivo que serve como guia e explicação geral sobre o projeto (o mesmo que você está lendo agora).

## 🔧 Como executar o código

**Pré-requisitos:** Python 3.11 ou superior com TensorFlow 2.17+, scikit-learn, OpenCV, pandas, matplotlib e Flask (`requirements.txt`); Node.js 20+ e o app Expo Go (SDK 58) no celular para o Ir Além 2. Testado com TensorFlow 2.20, Python 3.13 e Expo SDK 58 (React Native 0.88).

**1. Obter o código**

```bash
git clone https://github.com/fiap-ia-trabalho/fiap-ia-trabalho-2ano_cardioia-fase4-visao-computacional.git
cd fiap-ia-trabalho-2ano_cardioia-fase4-visao-computacional
pip install -r requirements.txt
```

**2. Parte 1 e Parte 2 (notebooks).** No Google Colab, abra cada notebook pelo GitHub (`Arquivo › Abrir notebook › GitHub`) e use `Ambiente de execução › Executar tudo`; a primeira célula clona o repositório e o dataset. Localmente: `jupyter notebook notebooks/`. Execute na ordem:

| Notebook | O que faz | Tempo aproximado |
|---|---|---|
| `01_preprocessamento.ipynb` | baixa o dataset, gera `data/processed/` e o manifesto | 1 min |
| `02_cnn_classificacao.ipynb` | treina e avalia as duas CNNs; protótipo interativo | 5 min com GPU T4, cerca de 25 min em CPU |
| `02b_validacao_cruzada.ipynb` | validação cruzada por paciente | 10 min com GPU, cerca de 45 min em CPU |
| `03_fairness_vieses.ipynb` | vieses e métricas de fairness | 2 min |

**3. Protótipo web (Flask).** Na raiz do repositório:

```bash
python app/backend/app.py        # abre em http://localhost:5000
curl -F "imagem=@radiografia.png" http://localhost:5000/api/prever   # API JSON
```

**4. App mobile (Ir Além 2).** Com o Flask rodando e o celular na mesma rede Wi-Fi:

```bash
cd app/mobile
npm install
npx expo start      # ler o QR code com o Expo Go
```

No app, informe `http://IP_DO_COMPUTADOR:5000` e toque em **Testar**. Detalhes em [`app/mobile/README.md`](app/mobile/README.md).


## 🗃 Histórico de lançamentos

* 1.0.0 - 04/12/2026
    * README no modelo da coordenação; relatório técnico completo movido para `docs/`
* 0.5.0 - 23/11/2026
    * Ir Além 2: app React Native integrado ao Flask, testado de ponta a ponta; roteiro do vídeo
* 0.4.0 - 23/11/2026
    * Ir Além 1: limitações do dataset, atalhos e métricas de fairness; relatório técnico
* 0.3.0 - 23/11/2026
    * Parte 2: validação cruzada por paciente; protótipo Flask
* 0.2.0 - 22/11/2026
    * Parte 2: CNN do zero e Transfer Learning com VGG16; métricas, Grad-CAM e painel interativo
* 0.1.0 - 22/11/2026
    * Parte 1: pipeline de pré-processamento, divisão por paciente e relatório

## 📋 Licença

<img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/cc.svg?ref=chooser-v1"><img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/by.svg?ref=chooser-v1"><p xmlns:cc="http://creativecommons.org/ns#" xmlns:dct="http://purl.org/dc/terms/"><a property="dct:title" rel="cc:attributionURL" href="https://github.com/agodoi/template">MODELO GIT FIAP</a> por <a rel="cc:attributionURL dct:creator" property="cc:attributionName" href="https://fiap.com.br">Fiap</a> está licenciado sobre <a href="http://creativecommons.org/licenses/by/4.0/?ref=chooser-v1" target="_blank" rel="license noopener noreferrer" style="display:inline-block;">Attribution 4.0 International</a>.</p>

As radiografias do dataset mantêm as licenças originais de cada imagem, registradas em `data/manifest.csv`; o uso neste projeto é estritamente acadêmico.
