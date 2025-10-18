# Demo IA - Detecção de Emoções e Objetos

Sistema interativo de detecção de emoções e objetos em tempo real usando visão computacional e aprendizado profundo.

## Sobre o Projeto

Este projeto foi desenvolvido por **Sid** como parte do **Projeto Manna**, para ser apresentado aos alunos da **Escola de Aplicação da UFPA (NPI)**. O objetivo é demonstrar de forma prática e interativa como a Inteligência Artificial pode "ver" e "entender" o mundo ao nosso redor.

### O que este projeto faz?

Imagine ensinar um computador a reconhecer quando você está feliz, triste ou surpreso. Ou fazer ele identificar objetos como um celular, uma garrafa ou um livro usando apenas uma câmera. Parece mágica? Na verdade, é ciência! Este projeto usa técnicas de **Inteligência Artificial** para:

- Detectar emoções no seu rosto em tempo real
- Identificar objetos que você mostra para a câmera
- Criar desafios interativos para você completar
- Mostrar como as IAs "aprendem" a reconhecer padrões

### Por que isso é importante?

A detecção de emoções e objetos tem várias aplicações no mundo real:

- **Saúde**: Ajudar pessoas com autismo a reconhecer emoções
- **Segurança**: Sistemas de reconhecimento facial em aeroportos
- **Carros autônomos**: Detectar pedestres, sinais de trânsito e obstáculos
- **Varejo**: Análise de comportamento de clientes em lojas
- **Educação**: Sistemas que adaptam o ensino baseado no engajamento do aluno

## Como funciona por trás dos panos?

### 1. Detecção de Objetos com YOLO

YOLO (You Only Look Once) é uma rede neural que consegue identificar múltiplos objetos em uma imagem de forma super rápida. Ele foi "treinado" olhando milhões de imagens e aprendendo padrões que diferenciam um celular de uma garrafa, por exemplo.

**Analogia**: É como quando você aprendeu a diferenciar um cachorro de um gato. No começo, alguém te mostrou vários exemplos, e seu cérebro foi aprendendo as diferenças. O YOLO faz a mesma coisa, mas com código!

### 2. Detecção de Emoções com DeepFace

O DeepFace analisa seu rosto e identifica micro-expressões que indicam diferentes emoções. Ele observa seus olhos, sobrancelhas, boca e outras características faciais para determinar se você está feliz, triste, surpreso, etc.

**Como funciona**:
- Primeiro, ele encontra seu rosto na imagem
- Depois, analisa pontos-chave do rosto (olhos, boca, nariz)
- Por fim, compara com padrões aprendidos de cada emoção

### 3. OpenCV - Os "Olhos" do Sistema

OpenCV é a biblioteca que captura imagens da sua webcam e permite que o programa "enxergue". Pense nele como a ponte entre o mundo físico (você na frente da câmera) e o mundo digital (os dados que a IA processa).

## Tecnologias Utilizadas

- **Python 3.8+**: A linguagem de programação usada
- **OpenCV**: Captura e processamento de vídeo
- **YOLOv8**: Rede neural para detecção de objetos
- **DeepFace**: Biblioteca para análise facial e detecção de emoções
- **TensorFlow**: Framework de aprendizado profundo que roda os modelos

## Requisitos do Sistema

### Software necessário:
- Python 3.8 ou mais recente
- Webcam funcionando (pode ser a do notebook)
- Windows, macOS ou Linux

### Hardware recomendado:
- 4GB de RAM no mínimo
- Processador moderno (últimos 5 anos)
- Webcam (interna ou USB)

## Instalação Passo a Passo

### Passo 1: Instale o Python

Se você ainda não tem o Python instalado:

**Windows**:
- Baixe em [python.org](https://www.python.org/downloads/)
- Durante a instalação, marque "Add Python to PATH"

**macOS**:
```bash
# Instale o Homebrew primeiro (se não tiver)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Depois instale o Python
brew install python@3.11
```

**Linux (Ubuntu/Debian)**:
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

### Passo 2: Clone o Repositório

```bash
# Clone o projeto
git clone https://github.com/seu-usuario/emotion_detection.git

# Entre na pasta do projeto
cd emotion_detection
```

### Passo 3: Crie um Ambiente Virtual

Um ambiente virtual mantém as dependências deste projeto separadas de outros projetos Python.

**Windows**:
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux**:
```bash
python3 -m venv venv
source venv/bin/activate
```

Quando o ambiente estiver ativo, você verá `(venv)` no início da linha do terminal.

### Passo 4: Instale as Dependências

**Para Windows e Linux**:
```bash
pip install -r requirements.txt
```

**Para macOS com processador Apple Silicon (M1/M2/M3)**:

Primeiro, edite o arquivo `requirements.txt`:
- Comente a linha `tensorflow>=2.13.0` (adicione # no início)
- Descomente a linha `# tensorflow-macos>=2.13.0` (remova o #)

Depois:
```bash
pip install -r requirements.txt
```

**Atenção**: A instalação pode demorar alguns minutos, pois são bibliotecas grandes!

### Passo 5: Execute o Programa

```bash
python main.py
```

Na primeira execução, o programa vai baixar alguns modelos automaticamente. Isso é normal e acontece apenas uma vez.

## Como Usar

### Controles durante o jogo:

- **Q**: Sair do programa
- **N**: Pular para um novo desafio
- **P**: Pausar ou retomar
- **H**: Mostrar ajuda na tela

### Entendendo o fluxo:

1. **Carregamento**: O programa carrega os modelos de IA
2. **Tutorial**: Instruções aparecem na tela
3. **Desafio**: O sistema pede para você fazer algo (mostrar uma emoção ou objeto)
4. **Execução**: Você tenta completar o desafio
5. **Resultado**: O sistema mostra se você conseguiu e sua pontuação
6. **Repetir**: Um novo desafio é gerado

### Exemplos de desafios:

- "Mostre felicidade!"
- "Apresente um celular"
- "Demonstre surpresa e mostre uma garrafa"

## Estrutura do Código

```
emotion_detection/
├── main.py                 # Loop principal do jogo
├── config.py               # Configurações (cores, estados, etc.)
├── challenge_system.py     # Lógica dos desafios e pontuação
├── computer_vision.py      # Detecção de objetos e emoções
├── game_state.py           # Estados do jogo (pausado, jogando, etc.)
├── ui.py                   # Interface gráfica
├── utils.py                # Funções auxiliares
├── data.py                 # Listas de objetos e emoções
├── requirements.txt        # Bibliotecas necessárias
└── yolov8n.pt             # Modelo YOLO (baixado automaticamente)
```

### Principais arquivos para explorar:

**Se você quer entender como funciona**:
- `computer_vision.py` - Veja como a detecção de objetos e emoções é feita
- `challenge_system.py` - Entenda a lógica dos desafios
- `main.py` - Loop principal que coordena tudo

**Se você quer personalizar**:
- `config.py` - Mude cores, velocidades, dificuldade
- `data.py` - Adicione novos objetos ou emoções
- `ui.py` - Modifique a aparência da interface

## Problemas Comuns e Soluções

### "Erro: Não foi possível abrir a webcam"

**Causa**: A câmera pode estar em uso ou desconectada.

**Solução**:
1. Feche outros programas que usam a câmera (Zoom, Teams, etc.)
2. Verifique se a câmera está conectada
3. Em `main.py` linha 36, tente mudar `cv2.VideoCapture(0)` para `cv2.VideoCapture(1)`

### "ImportError" ou erro ao importar bibliotecas

**Causa**: Dependências não instaladas corretamente.

**Solução**:
```bash
pip uninstall opencv-python ultralytics deepface tensorflow
pip install -r requirements.txt
```

### Programa muito lento

**Causa**: Processamento pesado para seu computador.

**Solução**:
- Feche outros programas
- Abra `config.py` e mude `INTERVALO_ANALISE_EMOCAO = 1.0` para `2.0` ou `3.0`
- Isso fará a análise ser menos frequente, mas mais rápida

### DeepFace demora muito na primeira vez

**Causa**: Na primeira execução, o DeepFace baixa modelos pré-treinados (cerca de 100MB).

**Solução**: Seja paciente! Isso só acontece uma vez. Os modelos ficam salvos em `~/.deepface/`

## Atividades Sugeridas para Aprendizado

### Para iniciantes:

1. Mude as cores da interface em `config.py`
2. Adicione novos objetos detectáveis em `data.py`
3. Ajuste o tempo dos desafios em `challenge_system.py`

### Para intermediários:

1. Adicione um novo tipo de desafio
2. Crie um sistema de ranking com arquivo JSON
3. Implemente som quando completar desafios

### Para avançados:

1. Adicione detecção de gestos com MediaPipe
2. Implemente salvamento de screenshots ao completar desafios
3. Crie um modo multiplayer local

## Para Professores e Educadores

Este projeto pode ser usado para ensinar:

- **Matemática**: Conceitos de vetores, matrizes e álgebra linear (base das redes neurais)
- **Física**: Processamento de imagens e luz
- **Programação**: Python, estruturas de dados, orientação a objetos
- **IA/ML**: Redes neurais, treinamento de modelos, visão computacional
- **Ética**: Discussões sobre privacidade, viés em IA, uso responsável

### Sugestões de discussão:

- Como garantir que sistemas de reconhecimento facial sejam justos para todas as etnias?
- Quais são os limites éticos do reconhecimento de emoções?
- A IA realmente "entende" emoções ou apenas reconhece padrões?

## Contribuindo com o Projeto

Quer melhorar este projeto? Contribuições são bem-vindas!

1. Faça um fork do repositório
2. Crie uma branch: `git checkout -b minha-melhoria`
3. Commit suas mudanças: `git commit -m 'Adiciona nova funcionalidade'`
4. Push para a branch: `git push origin minha-melhoria`
5. Abra um Pull Request

## Recursos para Aprender Mais

### Cursos gratuitos:
- [CS50's Introduction to AI with Python (Harvard)](https://cs50.harvard.edu/ai/)
- [Elements of AI (University of Helsinki)](https://www.elementsofai.com/)
- [Fast.ai - Practical Deep Learning](https://course.fast.ai/)

### Documentação:
- [OpenCV Tutorials](https://docs.opencv.org/master/d9/df8/tutorial_root.html)
- [YOLOv8 Documentation](https://docs.ultralytics.com/)
- [DeepFace GitHub](https://github.com/serengil/deepface)

### Vídeos (YouTube):
- 3Blue1Brown - Neural Networks
- Computerphile - AI e Machine Learning
- Código Fonte TV - Inteligência Artificial

## Créditos

**Desenvolvedor**: Sid
**Projeto**: Manna
**Instituição**: Escola de Aplicação da UFPA (NPI)
**Objetivo**: Educação e divulgação científica em Inteligência Artificial

## Licença

Projeto educacional desenvolvido para fins didáticos.

---

**Explore, aprenda e divirta-se com Inteligência Artificial!**

Dúvidas? Abra uma issue no GitHub ou fale com seu professor.
