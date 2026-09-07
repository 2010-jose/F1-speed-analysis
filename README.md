# Analisador de sessões de Fórmula 1

Este projeto usa a biblioteca [FastF1](https://docs.fastf1.dev/) para carregar dados oficiais de sessões de Fórmula 1 e gerar gráficos ou tabelas de análise.

O programa principal é o `f1other.py`. Ele substitui o antigo `f1speed.py`, pois também permite analisar a velocidade ao longo do circuito.

## Requisitos

- Python 3.9 ou superior
- Conexão com a internet na primeira consulta de uma sessão
- Dados disponíveis para o ano, GP e sessão escolhidos

## Bibliotecas

O programa utiliza:

- `fastf1`: carregamento de sessões, voltas e telemetria da Fórmula 1
- `matplotlib`: criação dos gráficos
- `pandas`: organização, cálculo e exibição dos dados

## Instalação

Abra o PowerShell ou o terminal na pasta `Fast F1`.

### 1. Verifique o Python

```powershell
python --version
```

Se o comando não funcionar no Windows, tente:

```powershell
py --version
```

### 2. Crie um ambiente virtual

Recomendado para manter as bibliotecas deste projeto separadas das demais instalações Python:

```powershell
python -m venv .venv
```

### 3. Ative o ambiente virtual

No PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

No Prompt de Comando:

```cmd
.venv\Scripts\activate
```

Se o PowerShell bloquear a ativação por política de execução, execute o PowerShell como usuário normal e use:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Depois, ative novamente o ambiente virtual.

### 4. Atualize o pip

```powershell
python -m pip install --upgrade pip
```

### 5. Instale as bibliotecas

```powershell
python -m pip install fastf1 matplotlib pandas
```

## Execução

Com o ambiente virtual ativado e dentro da pasta `Fast F1`, execute:

```powershell
python f1other.py
```

Se o sistema usar o comando `py`, execute:

```powershell
py f1other.py
```

O programa fará algumas perguntas:

1. Ano do GP
2. Nome do GP ou circuito, em inglês
3. Sessão que será analisada
4. Pilotos que serão comparados
5. Dado que será analisado

## Sessões aceitas

Use uma das seguintes opções quando o programa perguntar a sessão:

- `FP1`: primeiro treino livre
- `FP2`: segundo treino livre
- `FP3`: terceiro treino livre
- `Q`: classificação
- `R`: corrida
- `SQ`: classificação da Sprint
- `S`: Sprint

A disponibilidade de cada sessão depende do calendário do ano escolhido.

## Nome do GP ou circuito

Digite o nome em inglês. Exemplos:

```text
Monaco
Silverstone
Monza
Spa-Francorchamps
Suzuka
Bahrain
São Paulo
```

Também é possível usar o nome do evento conforme reconhecido pelo FastF1. Se o programa não encontrar a sessão, tente o nome oficial do circuito ou do GP.

## Seleção de pilotos

Depois de carregar a sessão, o programa exibirá as abreviações dos pilotos disponíveis, por exemplo:

```text
VER, HAM, LEC, NOR
```

- Pressione `Enter` para analisar todos os pilotos.
- Para comparar apenas alguns, informe as abreviações separadas por vírgulas:

```text
VER, LEC, NOR
```

Pilotos digitados incorretamente serão ignorados. Se nenhum piloto válido for informado, todos serão analisados.

## Dados disponíveis

O menu apresenta estas opções:

1. Velocidade ao longo do circuito
2. Acelerador
3. Freio
4. Marcha
5. RPM
6. DRS
7. Traçado GPS
8. Aceleração estimada
9. Tempos de volta
10. Tempos dos setores
11. Pneus e stints
12. Paradas nos boxes
13. Clima
14. Posições durante a sessão

As opções de telemetria, GPS e aceleração usam a volta mais rápida disponível de cada piloto.

### Gráficos

As opções abaixo abrem gráficos com o Matplotlib:

- Velocidade
- Acelerador
- Freio
- Marcha
- RPM
- DRS
- Traçado GPS
- Aceleração estimada
- Posições durante a sessão

Feche a janela do gráfico para o programa terminar a análise.

### Tabelas no terminal

Estas opções exibem os resultados diretamente no terminal:

- Tempos de volta
- Tempos dos setores
- Pneus e stints
- Paradas nos boxes
- Clima

## Cache dos dados

Na primeira execução de uma sessão, o FastF1 fará o download dos dados e isso pode demorar. O programa cria automaticamente a pasta:

```text
Fast F1/f1_cache/
```

As consultas seguintes podem ser mais rápidas porque os dados já estarão armazenados localmente.

A pasta de cache pode ocupar bastante espaço. Ela pode ser removida manualmente quando for necessário liberar espaço; os dados serão baixados novamente na próxima consulta.

Não é necessário criar a pasta manualmente.

## Exemplo de uso

```text
ANALISADOR DE SESSÕES DE FÓRMULA 1
======================================
Ano do GP: 2024
GP ou circuito (em inglês): Monaco
Sessão (FP1, FP2, FP3, Q, R, SQ ou S): Q
Pilotos separados por vírgula (Enter para todos): VER, LEC

DADOS DISPONÍVEIS
--------------------
 1. Velocidade ao longo do circuito
 2. Acelerador
 ...
14. Posições durante a sessão

Escolha o número do dado: 1
```

Nesse exemplo, será exibido um gráfico comparando a velocidade de Verstappen e Leclerc ao longo da volta mais rápida da classificação de Mônaco de 2024.

## Solução de problemas

### `ModuleNotFoundError: No module named 'fastf1'`

Instale as bibliotecas no mesmo ambiente Python usado para executar o programa:

```powershell
python -m pip install fastf1 matplotlib pandas
```

### O programa não encontra o GP

Confira:

- se o ano foi digitado corretamente;
- se o nome do GP ou circuito está em inglês;
- se a sessão realmente existiu naquele evento;
- se há conexão com a internet.

### Não há dados para uma opção

Algumas sessões podem não possuir todos os dados de telemetria, clima, pneus ou posições. Nesse caso, o programa informa que os dados não estão disponíveis.

### A janela do gráfico não aparece

Verifique se o Matplotlib está instalado corretamente:

```powershell
python -m pip install --upgrade matplotlib
```

Ao executar em um ambiente remoto ou sem interface gráfica, as opções de gráfico podem não funcionar.

## Desativar o ambiente virtual

Quando terminar, você pode sair do ambiente virtual com:

```powershell
deactivate
```

## Arquivos

- `f1other.py`: analisador principal
- `f1_cache/`: cache criado automaticamente pelo FastF1
- `README.md`: documentação do projeto

O antigo `f1speed.py` não é necessário para executar o analisador atual, pois a opção 1 de `f1other.py` já faz a comparação de velocidade ao longo do circuito.
