# Shark Predator: Cardume em Fuga

Simulação 2D em que o jogador controla um tubarão com o mouse e precisa conduzir um cardume de peixes até um cercado. Cada peixe segue regras de cardume (separação, alinhamento e coesão) e decide como fugir do tubarão por meio de um controlador de lógica fuzzy (Mamdani).

## Como executar

Requer Python 3.13 e [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run shark-predator
```

Controles: mouse para guiar o tubarão, botão esquerdo ou espaço para sprint, `R` reinicia, `G` mostra a grade, `+`/`-` mudam o número de peixes, `Esc`/`Q` saem.

Desenvolvimento:

```bash
uv run pytest          # testes
uv run ruff check .    # lint
uv run ruff format .   # formatação
```

## Estrutura

```
src/shark_predator/
├── config.py            parâmetros globais
├── ai/                  fuzzy.py (motor Mamdani) e flee_controller.py
├── agents/              shark.py e fish.py (agentes e seus estados)
├── simulation/          world, environment, flock, spatial_hash
├── ui/                  app (loop), renderer, hud, sprites
└── assets/
tests/                   espelha os pacotes de src/
```

---

## a. Conceitos de Engenharia de Software aplicados

### Orientação a objetos
Cada responsabilidade do domínio é uma classe com estado e comportamento próprios: `Shark` e `Fish` (agentes), `Environment` e `Pen` (ambiente), `Flock` (vizinhança do cardume), `FleeController` (decisão fuzzy), `World` (orquestração), e `Game`, `Renderer`, `Hud` e `Sprites` (interface).

### Padrão State
O comportamento muda conforme o estado do objeto. O padrão aparece em três pontos:

| Contexto | Interface | Estados concretos | O que cada estado decide |
|---|---|---|---|
| Peixe | `FishState` | `CalmState`, `FleeingState` | transição (`next`), reação ao tubarão (`react`) e regra de fadiga (`update_fatigue`) |
| Tubarão | `SharkState` | `CruiseState`, `SprintState` | velocidade máxima e transição por entrada do jogador (`on_input`) |
| Partida | `Phase` | `PlayingPhase`, `WonPhase` | contagem de tempo, condição de vitória e mensagem exibida |

Os estados não guardam dados do contexto, então existe uma única instância de cada (`CALM`, `FLEEING`, `CRUISE`, `SPRINT`, `PLAYING`, `WON`). Isso lembra o padrão Flyweight.

Para adicionar um comportamento novo, como um peixe `ExhaustedState`, bastam uma classe nova e as transições que levam até ela. A lógica dos estados existentes não muda (princípio aberto/fechado).

### Princípios SOLID e coesão
- Responsabilidade única: o `Flock` calcula forças de vizinhança, o `Environment` calcula colisões, o `Renderer` só desenha e o `Hud` só mostra informações.
- Aberto/fechado: novos estados entram por herança de `FishState`, `SharkState` ou `Phase`.
- Inversão de dependência (parcial): o `World` depende das abstrações de fase, e os agentes recebem o `Environment` e o `FleeController` por parâmetro, em vez de criá-los internamente. Isso permite testá-los isoladamente.
- Baixo acoplamento: `ai/` não conhece `agents/`, e `simulation/` não conhece `ui/`. 

### Organização em camadas e pacotes
As dependências seguem em sua maioria uma só direção: `ui → simulation → agents → ai`, com `config` compartilhado. A exceção é que `agents/shark.py` importa `Environment` de `simulation/`, o que cria uma dependência circular entre os dois pacotes. Cada pacote tem uma razão para mudar: o motor fuzzy não muda se o visual mudar.

### Separação entre lógica e apresentação
Só o pacote `ui/` importa pygame. A simulação (`World`) não o usa, e o `Renderer` e o `Hud` apenas leem o estado. Se faltar algum arquivo de sprite, o `Sprites` marca `ok=False` e o `Renderer` desenha formas primitivas (graceful degradation).

### Algoritmos e estruturas de dados
- Spatial hash: a busca de vizinhos consulta só as células próximas, com custo O(1) esperado por agente. O HUD mostra o número de pares verificados (`pair_checks`).
- Cache de sprites quantizados por ângulo, pânico e fadiga, para evitar rotacionar e tingir imagens a cada quadro.
- Passo de tempo limitado (`dt ≤ 1/30 s`), para a simulação não explodir numericamente em quedas de FPS.

### Ferramentas e práticas
- Ambiente reprodutível: `uv` gerencia as dependências, com `uv.lock` e `.python-version` na raiz.
- Lint e formatação com `ruff` (regras E, F, I, UP, B, SIM).
- Anotações de tipo na maior parte do código de `src/`, com `from __future__ import annotations`. Alguns métodos de estado e das fases ainda não têm anotação.
- Empacotamento com `pyproject.toml` e script de entrada `shark-predator`.

---

## b. Testes para verificar a qualidade do código

Os testes usam `pytest`, ficam em `tests/` (espelhando `src/`), somam 41 casos e rodam em frações de segundo, sem abrir janela e sem pygame.

### O que é testado

Motor e controlador fuzzy (`tests/ai/`):
- Funções de pertinência `trap` e `tri`: vértices, rampas, ombros e valores fora do intervalo.
- `Mamdani.infer`: sentido das regras, operador AND como mínimo e retorno do ponto médio quando nenhuma regra dispara.
- `FleeController`: monotonicidade. Ameaça perto gera fuga maior que ameaça longe, peixe cansado fica mais lento que o descansado, e aproximação agressiva aumenta o peso da fuga. Também confere o contador de chamadas.

Estados (`tests/agents/`, `tests/simulation/test_world_phase.py`):
- Todas as transições de `CalmState`/`FleeingState` e de `CruiseState`/`SprintState`.
- A fadiga sobe sob pânico, cai em calma e permanece entre 0 e 1.
- O sprint deixa o tubarão mais rápido, e ele não sai da tela.
- A partida vai de `PLAYING` para `WON` ao atingir a fração de vitória. `WON` é terminal, o tempo para de contar, e `reset()` volta ao início.

Ambiente e estruturas espaciais (`tests/simulation/`):
- `SpatialHash`: devolve só as células vizinhas, `clear` esvazia e coordenadas negativas ficam em células distintas.
- `Pen` e `Environment`: o interior do cercado, a abertura, a repulsão das rochas (limitada a norma 1), a correção rígida para quem entra numa rocha, a saída pelo lado mais curto para quem entra numa parede e a força de borda da tela.
- `Flock`: peixes muito próximos se repelem, um peixe isolado tem força zero, peixes fora do raio de percepção não influenciam a força e o número de pares verificados fica abaixo do total possível.

### Análise estática
`ruff check` roda sem avisos, e `ruff format` mantém um estilo único.

### Lacunas e próximos passos
- Não há testes automatizados da camada `ui/` nem de ponta a ponta.
- Faltam testes de propriedades da simulação inteira: limites da tela, ausência de peixes dentro de rochas, determinismo com `random.seed`, ausência de `NaN`.
- Falta medir a cobertura (`pytest-cov`) e verificar tipos (`mypy` ou `pyright`).

---

## c. Escolha de linguagem e framework

### Escolha: Python 3.13 + pygame
- Python: a linguagem tem boa leitura e permite iterar rápido em um protótipo. É a linguagem do ecossistema de IA e de lógica fuzzy, e a tipagem opcional dá segurança sem muita cerimônia. Suporta bem o paradigma orientado a objetos (classes abstratas, `dataclass`, `__slots__`), usado aqui para o padrão State.
- pygame: é uma camada fina sobre SDL. O programador escreve o próprio game loop, o que combina com o foco deste protótipo de simulação (cardume, fuzzy, spatial hash). A lógica fica toda no código, e os agentes são objetos Python comuns, fáceis de testar. O pygame também tem uma comunidade grande entre as bibliotecas Python para jogos e instala com `pip`/`uv`, sem editor nem exportação.
- Limite conhecido: a simulação é executada em Python puro, então o número de peixes está limitado pela CPU (daí o spatial hash e o cache de sprites). Para dezenas de milhares de agentes, seria preciso vetorizar com NumPy ou mudar de tecnologia.

### Alternativas consideradas

| Alternativa | Pontos fortes | Por que não foi escolhida |
|---|---|---|
| p5.js (JavaScript, no navegador) | Segue o modelo do Processing, roda no navegador sem instalação e é fácil de compartilhar por link | Fóruns relatam sketches que travam em JavaScript e rodam bem em Java. Os relatos são casos isolados, mas a [documentação oficial](https://www.github.com/processing/p5.js/wiki/Optimizing-p5.js-Code-for-Performance) reconhece que muitos métodos do p5 têm custo extra. Com centenas de agentes em simulação, o desempenho seria um risco |
| Processing (Java) | Linguagem compilada e de desempenho melhor que o p5.js em sketches pesados, segundo os relatos citados. IDE simples e boa integração com outras ferramentas, como Arduino | Resenhas apontam que ele não é a melhor escolha para aplicações de cálculo muito intenso. A IDE e o ciclo de Java trazem menos ferramentas de teste e gestão de pacotes do que `pytest`, `ruff` e `uv` |


### Fontes
- [Processing.js vs P5.js (SitePoint)](https://www.sitepoint.com/processing-js-vs-p5-js-whats-difference/)
- [Optimizing p5.js Code for Performance (wiki oficial)](https://www.github.com/processing/p5.js/wiki/Optimizing-p5.js-Code-for-Performance)
- [Processing vs p5.js (SaaSHub)](https://www.saashub.com/compare-processing-vs-p5-js)
- [Why does this JavaScript sketch lag compared to the Java sketch? (fórum do Processing)](https://discourse.processing.org/t/why-does-this-javascript-sketch-lag-compared-to-the-java-sketch/21019)
