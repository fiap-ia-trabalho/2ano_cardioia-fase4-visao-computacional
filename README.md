# CardioIA · Fase 4: Visão Computacional na Clínica

**Assistente Cardiológico Virtual:** protótipo que pré-processa radiografias de tórax públicas, classifica com redes neurais convolucionais (CNN do zero e Transfer Learning com VGG16) e apresenta o resultado de forma acessível em um notebook interativo, em uma página web (Flask) e em um app mobile (React Native).

Projeto acadêmico · FIAP · 2º ano de Inteligência Artificial · Fase 4, Capítulo 1.

> **Aviso:** exercício de faculdade. O modelo não foi validado clinicamente, foi treinado com imagens públicas de artigos científicos e tem vieses documentados neste repositório. Nada aqui deve ser usado para diagnóstico ou decisão médica.

---

## Grupo

| Integrante | RM | Principais responsabilidades |
|---|---|---|
| Cauan Otto Rodrigues Sousa | RM567940 | Parte 1: pipeline de pré-processamento, controle de qualidade e relatório da Parte 1 |
| Fernando A. Gurgel | RM567606 | Parte 2: CNN treinada do zero e validação cruzada por paciente (notebook 02b) |
| Iraci Monteiro Souza | RM567544 | Parte 2: Transfer Learning com VGG16, métricas e protótipo interativo; coordenação e README |
| Maria Luisa Rodrigues Nascimento | RM567659 | Ir Além 1: análise de vieses, métricas de fairness e relatório técnico |
| Rafaela Torres Martins | RM567735 | Ir Além 2: backend Flask, app React Native e vídeo de demonstração |

**Tutor:** Leonardo Ruiz Orabona · **Coordenador:** André Godoi

Grupo de 5 integrantes, dentro da estrutura recomendada (2 a 5). Cada parte teve um responsável principal, e todos revisaram notebooks e relatórios antes da entrega.

## Vídeo de demonstração (Ir Além 2)

▶️ **[PREENCHER: link do YouTube não listado, até 3 minutos]**

Roteiro cronometrado em [`docs/roteiro_video.md`](docs/roteiro_video.md).

---

## Sumário

1. [Resumo da entrega](#resumo-da-entrega)
2. [Onde está cada critério de avaliação](#onde-está-cada-critério-de-avaliação)
3. [Continuidade com as fases anteriores](#continuidade-com-as-fases-anteriores)
4. [Estrutura do repositório](#estrutura-do-repositório)
5. [Como executar](#como-executar)
6. [Parte 1: pré-processamento](#parte-1-pré-processamento)
7. [Parte 2: CNN do zero e Transfer Learning](#parte-2-cnn-do-zero-e-transfer-learning)
8. [Protótipo de apresentação](#protótipo-de-apresentação)
9. [Ir Além 1: ética e fairness](#ir-além-1-ética-e-fairness)
10. [Ir Além 2: app mobile](#ir-além-2-app-mobile)
11. [Governança e limitações](#governança-e-limitações)
12. [Referências](#referências)

---

## Resumo da entrega

* **Dataset público:** COVID-19 Image Data Collection (Cohen et al., 2020), 698 radiografias frontais de **424 pacientes** e 40 países, versão fixada por commit.
* **Tarefa:** classificar a radiografia em `covid` (padrão compatível com pneumonia por COVID-19) ou `nao_covid` (outras pneumonias, tuberculose ou sem achado).
* **Pipeline:** controle de qualidade (formatos, tamanhos, duplicatas por hash perceptual), conversão para cinza 8 bits, 224 × 224 preservando a proporção, CLAHE, divisão 70/15/15 **por paciente e por grupo de duplicatas**.
* **Modelos:** CNN de 5 camadas convolucionais treinada do zero e VGG16 pré-treinada no ImageNet com ajuste fino do bloco 5.
* **Avaliação:** acurácia, precisão, recall, F1, especificidade, AUC, matriz de confusão, intervalos de confiança por *bootstrap* e **validação cruzada agrupada por paciente**.
* **Protótipo:** painel interativo no Colab, página web e API em Flask, app React Native (Expo), todos com probabilidade, faixa "inconclusivo", mapa de calor Grad-CAM e aviso clínico.
* **Ir Além 1:** limitações do dataset, atalhos medidos, métricas de fairness por sexo, idade e incidência, mitigação testada.

## Onde está cada critério de avaliação

| Critério | Pontos | Onde está |
|---|---|---|
| Pipeline de pré-processamento implementado | 3 | [`notebooks/01_preprocessamento.ipynb`](notebooks/01_preprocessamento.ipynb), [`src/preprocessamento.py`](src/preprocessamento.py), relatório [`docs/relatorio_parte1_preprocessamento.pdf`](docs/relatorio_parte1_preprocessamento.pdf) |
| Treinamento e avaliação de CNN do zero | 2 | [`notebooks/02_cnn_classificacao.ipynb`](notebooks/02_cnn_classificacao.ipynb) seções 3 e 6, [`notebooks/02b_validacao_cruzada.ipynb`](notebooks/02b_validacao_cruzada.ipynb) |
| Implementação de Transfer Learning funcional | 2 | notebook 02, seções 4 e 6 (VGG16, extração + ajuste fino); notebook 02b |
| Apresentação dos resultados em protótipo simples | 2 | notebook 02, seção 8 (painel interativo); [`app/backend/`](app/backend/) (Flask) |
| Documentação clara | 1 | este README, relatórios em [`docs/`](docs/), notebooks comentados e salvos com saídas |
| Trabalho em equipe (extra) | 1 | seção [Grupo](#grupo): 5 integrantes |
| Ir Além 1: ética e fairness | | [`notebooks/03_fairness_vieses.ipynb`](notebooks/03_fairness_vieses.ipynb), [`docs/relatorio_ir_alem_1_etica_fairness.pdf`](docs/relatorio_ir_alem_1_etica_fairness.pdf) |
| Ir Além 2: app mobile | | [`app/mobile/`](app/mobile/) (React Native), [`app/backend/`](app/backend/) (Flask), vídeo acima |
| Prints das métricas | | [`reports/figuras/`](reports/figuras/) e seção [Parte 2](#parte-2-cnn-do-zero-e-transfer-learning) |

## Continuidade com as fases anteriores

* **Fase 1, base visual.** O feedback do professor apontou que nossas 108 imagens de ECG vinham de um único indivíduo, com baixa diversidade clínica. Nesta fase escolhemos um dataset com **424 pacientes independentes** e identificador de paciente, e fizemos exatamente o que a Fase 1 recomendava: divisão por paciente. Fomos além: encontramos **14 imagens repetidas com `patientid` diferentes** (a mesma radiografia publicada em dois artigos) e as agrupamos também.
* **Fase 1, governança.** Mantivemos o manifesto com hash SHA-256, origem, DOI, URL e **licença por imagem** ([`data/manifest.csv`](data/manifest.csv)).
* **Fase 2, vazamento.** Repetimos a medição de vazamento da Fase 2: uma divisão ingênua, imagem a imagem, colocaria **66% das imagens de teste** com o mesmo paciente ou uma duplicata no treino.
* **Fase 3, interfaces.** O protótipo web e o app seguem a ideia do portal da Fase 3: o resultado da IA é sempre mostrado com nível de confiança e aviso de apoio à decisão.

## Estrutura do repositório

```
fiap-ia-trabalho-2ano_cardioia-fase4-visao-computacional/
├── README.md
├── requirements.txt
├── data/
│   └── manifest.csv                  # 698 imagens: split, classe, paciente, sexo, idade, hash, licença, DOI
├── src/
│   ├── preprocessamento.py           # pipeline único (notebooks e Flask)
│   ├── modelagem.py                  # CNN do zero, VGG16, Grad-CAM, métricas
│   └── assistente.py                 # lógica do assistente usada pelo Flask
├── notebooks/                        # todos salvos COM as saídas
│   ├── 01_preprocessamento.ipynb     # Parte 1
│   ├── 02_cnn_classificacao.ipynb    # Parte 2 + protótipo interativo
│   ├── 02b_validacao_cruzada.ipynb   # Parte 2: estimativa robusta por paciente
│   └── 03_fairness_vieses.ipynb      # Ir Além 1
├── models/                           # cnn_do_zero.keras, vgg16_transfer.keras, metadados_modelo.json
├── reports/
│   ├── figuras/                      # prints de métricas, curvas, Grad-CAM, telas do protótipo
│   └── *.csv                         # métricas de teste, validação cruzada e fairness
├── app/
│   ├── backend/                      # Flask: página web + API /api/prever
│   └── mobile/                       # React Native (Expo SDK 58)
└── docs/
    ├── relatorio_parte1_preprocessamento.md / .pdf
    ├── relatorio_ir_alem_1_etica_fairness.md / .pdf
    └── roteiro_video.md
```

As imagens (`data/raw/` e `data/processed/`) **não** estão no repositório: são baixadas e regeneradas pelo notebook 01, porque várias licenças (CC BY-NC-SA, CC BY-NC-ND) restringem a redistribuição.

## Como executar

### No Google Colab (recomendado)

Abra cada notebook pelo GitHub no Colab (`File › Open notebook › GitHub`) e use `Ambiente de execução › Executar tudo`. A primeira célula clona este repositório e o dataset. Para o notebook 02, ative a GPU (T4).

| Notebook | Tempo aproximado |
|---|---|
| 01 pré-processamento | 1 minuto |
| 02 CNN e Transfer Learning | 5 min com GPU, cerca de 25 min só com CPU |
| 02b validação cruzada | 10 min com GPU, cerca de 45 min só com CPU |
| 03 fairness | 2 minutos |

### Localmente

```bash
git clone https://github.com/fiap-ia-trabalho/fiap-ia-trabalho-2ano_cardioia-fase4-visao-computacional.git
cd fiap-ia-trabalho-2ano_cardioia-fase4-visao-computacional
pip install -r requirements.txt
jupyter notebook notebooks/
```

### Protótipo web (Flask)

```bash
python app/backend/app.py          # abre em http://localhost:5000
```

API: `curl -F "imagem=@radiografia.png" http://localhost:5000/api/prever`

### App mobile

Ver [`app/mobile/README.md`](app/mobile/README.md): `cd app/mobile && npm install && npx expo start`, e ler o QR code com o Expo Go.

---

## Parte 1: pré-processamento

Relatório de 2 páginas: [`docs/relatorio_parte1_preprocessamento.pdf`](docs/relatorio_parte1_preprocessamento.pdf).

| Etapa | Resultado |
|---|---|
| Seleção | 950 registros → 866 raio-X → 782 frontais → **698** com achado conhecido |
| Classes | 478 `covid` · 220 `nao_covid` |
| Qualidade | 0 ilegíveis; 2 formatos, 4 modos de cor, 157 a 5.623 px; 15 pares de duplicatas (dHash 16 × 16) |
| Transformação | cinza 8 bits → 224 × 224 com proporção preservada → CLAHE → PNG |
| Divisão | treino 498 (303 pacientes) · validação 100 (62) · teste 100 (59), zero paciente em comum |
| Normalização | [0, 1] na CNN do zero; média do ImageNet na VGG16 (dentro do modelo) |
| Aumento de dados | rotação ±5°, deslocamento 5%, zoom 10%, contraste 10%; **sem espelhamento** (inverteria o coração) |

![Etapas do pipeline](reports/figuras/01_etapas_pipeline.png)

## Parte 2: CNN do zero e Transfer Learning

| | CNN do zero | VGG16 (Transfer Learning) |
|---|---|---|
| Parâmetros treináveis | 388 mil | 66 mil (fase A) e 7,1 milhões (fase B, bloco 5 liberado) |
| Treino | Adam 1e-3, até 40 épocas, parada pela AUC de validação | fase A: cabeça nova, Adam 1e-3; fase B: ajuste fino, Adam 1e-5 |
| Desbalanceamento | pesos de classe | pesos de classe |
| AUC na validação | 0,70 | **0,77** (modelo escolhido) |
| AUC no teste | 0,42 | 0,57 |
| AUC na validação cruzada | 0,61 ± 0,09 | 0,76 ± 0,06 |

### Resultados no conjunto de teste (100 imagens, 59 pacientes nunca vistos)

![Tabela de métricas no teste](reports/figuras/02_tabela_metricas_teste.png)

![Matrizes de confusão e ROC](reports/figuras/02_matrizes_confusao_roc.png)

### Validação cruzada por paciente

Como o teste tem só 100 imagens, repetimos a avaliação com **5 folds agrupados por paciente, 2 repetições** ([`notebooks/02b_validacao_cruzada.ipynb`](notebooks/02b_validacao_cruzada.ipynb)). Média ± desvio-padrão dos 10 folds:

| Abordagem | AUC | Acurácia | F1 macro | Recall | Especificidade |
|---|---|---|---|---|---|
| CNN do zero | 0,61 ± 0,09 | 0,62 ± 0,12 | 0,45 ± 0,09 | 0,77 ± 0,35 | 0,29 ± 0,39 |
| **VGG16 (Transfer Learning, extratora)** | **0,76 ± 0,06** | **0,73 ± 0,03** | **0,69 ± 0,04** | 0,78 ± 0,04 | 0,61 ± 0,08 |
| Baseline só com metadados (país, site, incidência; sem pixel) | 0,91 ± 0,04 | 0,86 ± 0,05 | 0,83 ± 0,06 | 0,92 ± 0,06 | 0,73 ± 0,12 |

![Validação cruzada](reports/figuras/02b_validacao_cruzada.png)

### O que os números dizem

1. **Transfer Learning venceu a CNN do zero** em todas as formas de avaliação: AUC de validação 0,77 contra 0,70, AUC no teste 0,57 contra 0,42 e validação cruzada 0,76 contra 0,61. Com cerca de 500 imagens de treino, uma rede que já sabe extrair bordas e texturas do ImageNet aprende muito mais que uma rede começando do zero, como visto em aula.
2. **O teste de 100 imagens foi um sorteio desfavorável.** A AUC da VGG16 caiu de 0,77 (validação) para 0,57 (teste), e o intervalo de 95% do teste vai de 0,41 a 0,76. Na validação cruzada, a mesma abordagem varia de 0,65 a 0,82 entre folds. Com cerca de 60 pacientes por conjunto, **quais** pacientes caem no teste pesa tanto quanto o modelo. Por isso tratamos a validação cruzada como estimativa principal e não escolhemos outra divisão de teste para "melhorar" o número, o que seria olhar o teste.
3. **A CNN do zero ficou instável.** A acurácia de validação oscilou entre 0,34 e 0,75 de uma época para outra, e no teste ela previu quase tudo como não COVID com limiar 0,5 (recall 4%). O desvio de 0,35 no recall da validação cruzada mostra o mesmo comportamento: dependendo do fold, ela pende toda para um lado.
4. **O resultado mais importante é o baseline de metadados.** Sem olhar nenhum pixel, só sabendo o país, o site de origem e a incidência, uma regressão logística chega a AUC 0,91, acima das duas CNNs. O dataset "entrega" o rótulo pela origem da imagem. Isso explica por que modelos treinados com este tipo de dataset chegam a números altos que não se mantêm em hospitais externos (DeGrave et al., 2021), e por que nós, ao dividir por paciente e remover duplicatas, obtivemos números bem mais modestos e mais honestos. Analisamos esse risco no Ir Além 1.
5. **Comparação com a Fase 2:** lá o vazamento inflava a acurácia em 6 pontos; aqui, a divisão ingênua colocaria 66% das imagens de teste com um "irmão" no treino.

### Onde a rede olha (Grad-CAM)

![Grad-CAM](reports/figuras/02_gradcam_exemplos.png)

Nos acertos, o calor fica em geral sobre os campos pulmonares e o mediastino. Nos **dois falsos positivos com probabilidade 0,99 e 1,00**, o calor está sobre as **letras de marcação ("R", "L") e o texto "PORTABLE"** no canto da imagem, e não no pulmão. É a evidência visual do atalho medido pelo baseline de metadados: a rede aprendeu que certos marcadores, típicos de aparelhos portáteis de UTI, aparecem mais em pacientes com COVID-19. A correção proposta (recortar só a região pulmonar antes da CNN) está no Ir Além 1.

## Protótipo de apresentação

Três formas de usar o mesmo modelo, com o mesmo pipeline e os mesmos limiares (`models/metadados_modelo.json`):

1. **Notebook interativo** (notebook 02, seção 8): botão de upload no Colab e painel com radiografia, Grad-CAM, barra de probabilidade, faixa inconclusiva (0,35 a 0,65) e aviso.
2. **Página web em Flask** (`app/backend/`): mesmo painel no navegador; a imagem não é gravada.
3. **App mobile** (Ir Além 2).

![Protótipo Flask](reports/figuras/04_prototipo_flask.png)

![Painel no notebook](reports/figuras/02_prototipo_exemplo_3.png)

## Ir Além 1: ética e fairness

Relatório técnico de 2 páginas: [`docs/relatorio_ir_alem_1_etica_fairness.pdf`](docs/relatorio_ir_alem_1_etica_fairness.pdf). Principais achados:

* **Atalhos:** sem olhar nenhum pixel, país, site de origem e incidência preveem o rótulo com AUC 0,89 no teste (0,91 na validação cruzada). A origem da imagem "entrega" a classe.
* **Idade:** razão de impacto desigual de 0,52 (abaixo da regra dos 80%): o modelo diz "COVID" para 83% dos idosos sem a doença e encontra só 57% dos jovens doentes.
* **Incidência:** imagens sem COVID-19 recebem probabilidade média 0,39 em PA e 0,72 em AP; o modelo associa paciente acamado a COVID-19.
* **Sexo:** sensibilidade parecida, mas mais alarmes falsos em mulheres, com intervalo de confiança largo.
* **Mitigação testada:** limiares por incidência reduzem a diferença de oportunidade de 0,26 para 0,14, ao custo de muitos falsos positivos. Propomos dados brasileiros, segmentação pulmonar, validação externa e fairness como critério de liberação.

![Fairness por grupo](reports/figuras/03_fairness_por_grupo.png)

## Ir Além 2: app mobile

App em **React Native (Expo SDK 58)** em [`app/mobile/`](app/mobile/), integrado ao **backend Flask** pela rota `POST /api/prever`.

* Tela única: endereço do servidor com teste de conexão, escolha da imagem (galeria ou câmera), envio e cartão de resultado.
* Exibe a **categoria detectada pela CNN** em um selo colorido (vermelho: compatível com COVID-19; azul: não COVID-19; laranja: inconclusivo), a probabilidade, a barra com a zona inconclusiva, o Grad-CAM e o aviso.
* Código separado em `src/api.js` (chamadas HTTP), `src/config.js` e componentes `CartaoResultado` e `BarraProbabilidade`.
* Verificado: compila para Android e web (`npx expo export`), e a versão web foi testada de ponta a ponta contra o Flask (telas abaixo).

| Escolha da imagem | Resultado |
|---|---|
| ![App: escolha](reports/figuras/04_app_mobile_1_escolha.png) | ![App: resultado](reports/figuras/04_app_mobile_2_resultado.png) |

---

## Governança e limitações

* **Origem e licença:** imagens públicas, anonimizadas pelos autores das publicações; licença registrada por imagem no manifesto (maioria CC BY-NC-SA e CC BY; 235 sem licença declarada). Uso estritamente acadêmico.
* **LGPD:** imagem médica é dado pessoal sensível (art. 11). O protótipo não armazena imagens enviadas e não registra dados de pacientes.
* **Humano no circuito:** o assistente sugere, mostra a confiança e onde olhou, e se declara inconclusivo perto do limiar. A decisão é sempre do médico.
* **Limitações:** dataset pequeno e montado a partir de artigos (casos típicos e graves); atalhos de origem e incidência medidos; quase nenhuma imagem latino-americana; nenhum paciente pediátrico; teste com 100 imagens; nenhuma validação clínica ou externa.
* **Reprodutibilidade:** commit do dataset fixado, sementes fixas, notebooks salvos com saídas, versões em `requirements.txt` e em `models/metadados_modelo.json`.

## Referências

* Cohen, J. P.; Morrison, P.; Dao, L. et al. *COVID-19 Image Data Collection: Prospective Predictions Are the Future*. arXiv:2006.11988, 2020. https://github.com/ieee8023/covid-chestxray-dataset
* Simonyan, K.; Zisserman, A. *Very Deep Convolutional Networks for Large-Scale Image Recognition* (VGG16). ICLR, 2015.
* Selvaraju, R. R. et al. *Grad-CAM: Visual Explanations from Deep Networks via Gradient-based Localization*. ICCV, 2017.
* DeGrave, A. J.; Janizek, J. D.; Lee, S.-I. *AI for radiographic COVID-19 detection selects shortcuts over signal*. Nature Machine Intelligence, 2021.
* Zuiderveld, K. *Contrast Limited Adaptive Histogram Equalization*. Graphics Gems IV, 1994.
* Brasil. Lei nº 13.709/2018 (LGPD), arts. 6º e 11.
* FIAP. Fase 4, Cap. 1 (Visão Computacional na Clínica) e Cap. 11 (Decifrando Imagens: arquiteturas e fine-tuning).
