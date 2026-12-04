---
title: "CardioIA Fase 4 · Parte 1: Relatório do pipeline de pré-processamento"
subtitle: "Visão Computacional na Clínica · Assistente Cardiológico Virtual"
---

**Grupo:** Cauan Otto Rodrigues Sousa (RM567940), Fernando A. Gurgel (RM567606), Iraci Monteiro Souza (RM567544), Maria Luisa Rodrigues Nascimento (RM567659), Rafaela Torres Martins (RM567735). **Notebook:** `notebooks/01_preprocessamento.ipynb`.

## 1. Dataset escolhido e por quê

Usamos o **COVID-19 Image Data Collection** (Cohen et al., 2020), radiografias de tórax públicas no GitHub (`ieee8023/covid-chestxray-dataset`), fixado no commit `7854329` para que qualquer pessoa obtenha exatamente as mesmas imagens. Escolhemos este dataset por quatro motivos: ele traz **identificador de paciente**, o que permite dividir treino e teste sem vazamento (ponto levantado no feedback da Fase 1, em que nossas imagens vinham de um único indivíduo); traz **sexo e idade**, necessários para medir *fairness* no Ir Além 1; registra a **licença de cada imagem**; e baixa com `git`, sem conta no Kaggle. A radiografia de tórax é o exame de imagem mais pedido no pronto-socorro de cardiologia, porque dispneia e dor torácica podem ter causa cardíaca ou pulmonar.

## 2. Seleção e rótulo

| Etapa | Imagens |
|---|---|
| `metadata.csv` completo | 950 |
| só raio-X (sai tomografia) | 866 |
| só incidência frontal (PA, AP, AP deitado) | 782 |
| só achado conhecido (sai `todo` e `Unknown`) | **698** |

O rótulo é binário: **`covid`** (478 imagens) quando o achado contém COVID-19, e **`nao_covid`** (220) para outras pneumonias, tuberculose e exames sem achado. As outras 25 categorias têm, em sua maioria, menos de 20 imagens, poucas para treinar e avaliar uma CNN. São 424 pacientes distintos.

## 3. Controle de qualidade

* **Arquivos:** nenhum arquivo ilegível. Os 698 chegam em 2 formatos (486 JPEG, 212 PNG), 4 modos de cor (394 RGB, 193 cinza, 108 RGBA, 3 paleta) e tamanhos de 157 a 5.623 pixels de lado.
* **Duplicatas:** nenhuma cópia idêntica por SHA-256, mas o hash perceptual dHash 16 × 16 encontrou **15 pares da mesma radiografia** com compressão ou tamanho diferentes. **Em 14 deles os `patientid` são diferentes**: é a mesma imagem publicada em dois artigos e cadastrada como dois pacientes. A divisão só por paciente não pegaria esses casos. Testamos antes o dHash 8 × 8, que gerou dezenas de falsos pares (radiografias são parecidas em baixa resolução); com 16 × 16 há um vão claro entre 3 e 12 bits de diferença, e o limiar 6 fica nele.
* **Tratamento:** unimos `patientid` e pares de duplicatas em um **grupo de divisão** (*union-find*), resultando em 418 grupos. Um grupo inteiro sempre fica no mesmo conjunto. Pares com classes diferentes seriam removidos (rótulo contraditório); não houve nenhum.

## 4. Pipeline de transformação

Todas as funções estão em `src/preprocessamento.py`, o mesmo arquivo importado pelo backend Flask, para que a imagem enviada no protótipo receba o tratamento idêntico ao do treino.

| Passo | O que faz | Justificativa |
|---|---|---|
| 1. Orientação EXIF | gira a imagem conforme o metadado | foto de celular chega girada |
| 2. Conversão de formato | qualquer modo para cinza 8 bits; RGBA composto sobre fundo preto | radiografia tem um canal; fundo preto é o ar fora do corpo |
| 3. Redimensionamento | 224 × 224 **preservando a proporção**, com borda preta | esticar deformaria o tórax e o coração (índice cardiotorácico); 224 é a entrada da VGG16 |
| 4. Equalização CLAHE | contraste local, limite 2,0, grade 8 × 8 | padroniza imagens de hospitais e aparelhos diferentes |
| 5. Gravação | PNG sem perda + arrays `.npz` + `data/manifest.csv` | JPEG adicionaria artefatos; o manifesto guarda origem, licença e hash de cada imagem |
| 6. Normalização | [0, 1] na CNN do zero; média do ImageNet (BGR) na VGG16 | cada rede recebe a escala em que seus pesos funcionam |

A normalização e o aumento de dados ficam **dentro do modelo**, como camadas do Keras. Conferimos no notebook 02 que a camada interna produz o mesmo resultado que o `preprocess_input` oficial da VGG16.

## 5. Divisão em treino, validação e teste

Proporção 70 / 15 / 15, estratificada pela classe e **agrupada pelo grupo de divisão** (`StratifiedGroupKFold`).

| Conjunto | Imagens | Pacientes | % COVID |
|---|---|---|---|
| Treino | 498 | 303 | 68% |
| Validação | 100 | 62 | 68% |
| Teste | 100 | 59 | 69% |

Verificamos por código que **nenhum paciente, grupo ou hash aparece em mais de um conjunto**. Para medir o que isso evita, fizemos também a divisão ingênua, imagem a imagem: **69 das 105 imagens de teste (66%) teriam o mesmo paciente ou uma duplicata no treino**, e a acurácia medida seria inflada. As proporções de sexo, faixa etária e incidência ficaram próximas nos três conjuntos.

## 6. Desbalanceamento e aumento de dados

* **Pesos de classe** balanceados, calculados só no treino: 1,59 para `nao_covid` e 0,73 para `covid`. O baseline "sempre COVID" acerta 69% do teste; é o número que as CNNs precisam superar, e por isso reportamos também F1, especificidade e AUC.
* **Aumento de dados, só no treino:** rotação até ±5°, deslocamento até 5%, zoom até 10% e contraste até 10%, simulando posicionamento e exposição diferentes. **Não usamos espelhamento horizontal**: ele põe o coração à direita (dextrocardia), um erro de domínio para um projeto de cardiologia.

## 7. Limitações já identificadas

A classe `covid` concentra mais homens, mais idosos e quase todas as imagens de paciente deitado (UTI), e não há imagens do Brasil nem de crianças. Esses atalhos possíveis são medidos no Ir Além 1.
