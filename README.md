# Gerador RSM

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24685973.svg)](https://doi.org/10.5281/zenodo.24685973)

Aplicativo gratuito e de código aberto para visualizar **superfícies de resposta** (RSM):
digite a equação do modelo, ajuste as variáveis com controles deslizantes e veja o
gráfico 3D, o contorno 2D ou uma superfície 3D interativa. Também permite comparar o modelo
com pontos experimentais (CSV ou Excel). Funciona **100% offline**, sem chaves de API nem contas.

## Instalar (Windows)

1. Acesse a página de [Releases](../../releases) e baixe o `RSM_Setup.exe`.
2. Execute o instalador. Não precisa de Python nem de permissão de administrador.
3. Abra o **Gerador RSM** pelo atalho. O navegador abre sozinho.
4. Para fechar, basta fechar a aba do navegador (ou usar o botão **Encerrar programa** no menu lateral).

> **Aviso do Windows:** como o instalador não tem assinatura digital paga, o SmartScreen pode mostrar
> "O Windows protegeu seu PC". Clique em **Mais informações → Executar assim mesmo**.

## Como usar

- **Aba Equação:** escreva o modelo (ex.: `a + b*X + c*Y + d*X*Y`). Cada letra além de X e Y vira um controle deslizante.
- **Aba Dados:** carregue um `.csv` (separado por vírgula, `;` ou tab) ou `.xlsx` com os pontos medidos.
- **Aba Gráfico:** nomes e faixas dos eixos, escala real, cores e estilo. Há opção de baixar a figura em PNG (300 dpi).

## Rodar a partir do código-fonte

```bash
pip install -r requirements.txt
streamlit run app_rsm.py
```

Requer Python 3.11 ou 3.12.

## Gerar o instalador (para desenvolvedores)

1. Instale o [Python 3.12](https://www.python.org/downloads/) e o [Inno Setup 6](https://jrsoftware.org/isinfo.php).
2. Dê dois cliques em `build_windows.bat` (gera `dist\RSM\RSM.exe`).
   Use `build_windows.bat debug` para manter uma janela de terminal e ver mensagens de erro.
3. Abra `instalador.iss` no Inno Setup e clique em **Compile** (gera `instalador\RSM_Setup.exe`).
4. Se o programa não abrir, veja o log em `%LOCALAPPDATA%\GeradorRSM\rsm.log`.

## Créditos e como citar

Criado por **Francisquini** ([ORCID](https://orcid.org/0009-0009-4316-5036) · [Currículo Lattes](https://busca-cv-lattes.cnpq.br/curriculo/8499246408465393)) & **Oliveira** ([ORCID](https://orcid.org/0000-0001-8355-3716) · [Currículo Lattes](https://busca-cv-lattes.cnpq.br/curriculo/9575861118583449)), com o auxílio do **Claude**, IA da [Anthropic](https://www.anthropic.com).
Se o programa ajudou no seu trabalho, por favor cite:

> Francisquini & Oliveira. Gerador RSM: visualização de superfícies de resposta [software]. 2026.
> Zenodo. https://doi.org/10.5281/zenodo.24685973. Desenvolvido com o auxílio do Claude (Anthropic).

O GitHub também gera a citação pelo botão **Cite this repository** (arquivo `CITATION.cff`).

## Licença

Código sob [licença MIT](LICENSE). O app usa as bibliotecas livres Streamlit (Apache 2.0),
Pandas e NumPy (BSD), Matplotlib (licença permissiva própria), openpyxl (MIT) e Plotly.js (MIT).
