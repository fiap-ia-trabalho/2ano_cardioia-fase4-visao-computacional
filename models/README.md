# Modelos treinados

| Arquivo | Origem | Uso |
|---|---|---|
| `cnn_do_zero.keras` | notebook 02, seção 3 | comparação (Parte 2) |
| `vgg16_transfer.keras` | notebook 02, seção 4 | modelo padrão do Flask e do app |
| `metadados_modelo.json` | notebook 02, seção 9 | limiar, zona inconclusiva, métricas e versão do dataset |

Os modelos recebem a imagem já pré-processada por `src/preprocessamento.py::preprocessar` (uint8, 224 × 224, 1 canal) convertida para float; normalização e aumento de dados estão dentro do modelo.

O arquivo da VGG16 tem cerca de 59 MB (salvo sem o estado do otimizador por `modelagem.salvar_para_inferencia`): suba pelo `git push` (o upload pelo site do GitHub aceita só até 25 MB). Se preferir não versionar, execute o notebook 02 para regenerá-lo.
