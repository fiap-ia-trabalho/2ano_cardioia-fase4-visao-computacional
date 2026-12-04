---
title: "CardioIA Fase 4 · Ir Além 1: Ética e Governança em Visão Computacional"
subtitle: "Relatório técnico de vieses e fairness"
---

**Grupo:** Cauan Otto Rodrigues Sousa (RM567940), Fernando A. Gurgel (RM567606), Iraci Monteiro Souza (RM567544), Maria Luisa Rodrigues Nascimento (RM567659), Rafaela Torres Martins (RM567735). **Notebook:** `notebooks/03_fairness_vieses.ipynb`. **Modelo avaliado:** VGG16 com Transfer Learning (Parte 2), teste de 100 imagens de 59 pacientes não vistos.

## 1. Limitações do dataset

| Limitação | Evidência | Risco |
|---|---|---|
| Desbalanceamento | 478 COVID-19 × 220 outras (68%) | acurácia enganosa; o "sempre COVID" acerta 69% |
| Sexo | 60% de homens na classe COVID-19, 49% na outra; 9% sem sexo | o modelo pode usar traços ligados ao sexo como pista |
| Idade | COVID-19 mais idosa; nenhuma criança (mínimo 18 anos); 20% sem idade | uso pediátrico sem evidência |
| Geografia | 40 países, maioria Itália, Alemanha e Reino Unido; **só 3 imagens da América Latina (1 do Brasil)** | desempenho desconhecido na população e nos aparelhos do SUS |
| Origem | casos publicados em artigos e sites (Radiopaedia, Eurorad, SIRM) | viés de seleção para casos típicos e graves |
| Várias imagens por paciente | 38% dos pacientes têm mais de uma imagem; 14 imagens duplicadas com `patientid` diferente | vazamento, tratado na Parte 1 |

**Atalhos medidos.** Treinamos uma regressão logística **sem nenhum pixel**, só com metadados, e medimos a AUC no mesmo teste: **país 0,84, site de origem 0,81 e os dois com a incidência 0,89** (0,91 ± 0,04 na validação cruzada), enquanto a VGG16 obteve 0,57 no teste e 0,76 na validação cruzada. Ou seja, saber de onde a imagem veio prevê o rótulo melhor que olhar o pulmão. Uma CNN consegue "ver" a origem (letras, marcadores, enquadramento, compressão), e esse é o maior risco ético do dataset: um modelo que acerta pelo motivo errado e falha no primeiro hospital novo.

## 2. Métricas de fairness aplicadas

Calculamos, por grupo, taxa de seleção, TPR (sensibilidade), FPR e PPV, e entre grupos: **diferença de paridade demográfica (DPD)**, **razão de impacto desigual (DIR**, regra dos 80%), **diferença de igualdade de oportunidade (EOD**, diferença de TPR) e **diferença de chances equalizadas (EqOdds)**. Intervalos de 95% por *bootstrap* agrupado por paciente; as métricas manuais foram conferidas com a biblioteca `fairlearn`.

| Atributo | Grupos (n) | TPR por grupo | FPR por grupo | DIR | EOD [IC 95%] | EqOdds [IC 95%] |
|---|---|---|---|---|---|---|
| Sexo | M (59), F (31) | 0,74 · 0,68 | 0,38 · 0,75 | 0,91 | 0,06 [0,00 a 0,41] | 0,38 [0,08 a 0,80] |
| Faixa etária | >60 (39), ≤40 (26), 41 a 60 (24) | 0,81 · 0,57 · 0,74 | 0,83 · 0,25 · 0,40 | **0,52** | 0,24 [0,08 a 0,58] | **0,58** [0,31 a 1,00] |
| Incidência | PA (50), AP (30), AP deitado (20) | 0,64 · 0,74 · 0,90 | 0,29 · 0,71 · 0,70 | 0,68 | 0,26 [0,06 a 0,50] | 0,43 [0,27 a 0,93] |

**Leitura.** Por sexo, a sensibilidade é parecida, mas mulheres sem COVID-19 recebem alarme falso duas vezes mais (FPR 0,75 × 0,38), com intervalo largo. Por **idade** o viés é o mais claro: o modelo diz "COVID" para 83% dos idosos sem a doença e encontra só 57% dos jovens com a doença; a DIR de 0,52 está bem abaixo de 0,8. O modelo parece ter aprendido "idoso = COVID", reflexo direto da composição do dataset. Por **incidência**, a probabilidade média dada a imagens **sem** COVID-19 no teste é 0,39 em PA, 0,72 em AP e 0,68 em AP deitado: a rede empurra pacientes acamados para "COVID" independentemente da doença, confirmando o atalho apontado na Parte 1.

## 3. Mitigação testada

Aplicamos **limiares por incidência**, escolhidos na validação para garantir sensibilidade de pelo menos 90% em cada grupo (critério de triagem). No teste, a EOD caiu de 0,26 para 0,14, a EqOdds de 0,43 para 0,16 e a DIR subiu de 0,68 para 0,82, com acurácia de 0,64 para 0,68. O custo apareceu na especificidade: o FPR em PA subiu de 0,29 para 0,86, porque o limiar de PA ficou em 0,06. **Conclusão: o pós-processamento iguala os grupos, mas não cria informação que o modelo não tem**; com um modelo fraco, igualar significa alarmar quase todos. Não aplicamos limiar por **sexo** ou **idade**: tratar pacientes de forma diferente por essas características exige justificativa clínica e esbarra no princípio da não discriminação da LGPD (art. 6º, IX).

## 4. Práticas de mitigação propostas

1. **Dados antes do modelo:** coletar amostra brasileira (SUS e rede privada), com consentimento, aprovação em comitê de ética e balanceamento por sexo, idade e incidência.
2. **Cortar o atalho:** segmentar os pulmões e treinar só na região pulmonar; remover textos e marcadores; padronizar a incidência ou incluí-la explicitamente como variável controlada.
3. **Validação externa** em hospital que não contribuiu com o treino, antes de qualquer uso.
4. **Fairness como critério de liberação:** cada nova versão só sobe se EOD por sexo e idade ficar abaixo de um limite acordado com a equipe clínica, sempre reportada com intervalo de confiança.
5. **Humano no circuito:** o protótipo já declara "inconclusivo" perto do limiar, mostra o Grad-CAM e o aviso de que o laudo é do médico; propomos registrar a decisão do médico para auditoria.
6. **LGPD:** imagem de saúde é dado pessoal sensível (art. 11). O protótipo não grava as imagens recebidas; uma versão real exigiria base legal, anonimização e relatório de impacto (RIPD).

## 5. Implicações éticas

O maior risco não é o modelo errar, e sim errar **de forma sistemática contra um grupo** sem que ninguém perceba. Um sistema que alarma idosos sem COVID-19 gera isolamento e exames desnecessários; um que perde jovens doentes atrasa o tratamento. Por isso concluímos que este modelo **não deve ser usado com pacientes**: ele serve para demonstrar o pipeline e, sobretudo, para mostrar como medir esses problemas antes que cheguem à clínica.
