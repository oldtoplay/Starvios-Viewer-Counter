# Histórico de alterações

## v1.0.8 — 15/12/2026

- Adicionado o logotipo S da Starvios como ícone do executável Windows, tanto na versão standalone quanto no executável incluído no ZIP.
- Aplicado o mesmo ícone à janela principal e à barra de tarefas, mantendo o ícone original do System Tray.

## v1.0.7 — 16/12/2026

- Corrigido o texto abaixo do contador de espectadores para aparecer em uma única linha: “Starvios Viewer Counter - Projeto independente”.

## v1.0.6 — 16/12/2026

- Aumentada a altura da janela Sobre de 330 px para 380 px para deixar o botão FECHAR totalmente visível, com espaço inferior adequado.

## v1.0.5 — 16/12/2026

- Ajustado o desenho dos botões: cantos menores, suaves e contínuos, sem círculos aparentes.
- Adicionada verificação automática da última Release pública do GitHub ao iniciar o aplicativo.
- Quando há uma versão mais recente, a interface informa a versão disponível e exibe o botão VISUALIZAR.
- Quando o aplicativo está atualizado ou não há conexão, o aviso e o botão permanecem ocultos.
- A verificação ocorre em segundo plano e não envia dados da transmissão ou configurações pessoais.

## v1.0.4 — 16/12/2026

- Botões de ação redesenhados com cantos arredondados.
- Versão do aplicativo exibida após o texto VIEWER COUNTER.
- Removido o config.ini padrão do ZIP de distribuição para preservar as configurações pessoais durante atualizações.
- Aplicativo continua funcionando sem config.ini, usando padrões e criando o arquivo ao salvar as configurações.

## v1.0.3 — 16/12/2026

- Janela principal definida em tamanho fixo de 700 × 800 px.
- Redimensionamento manual desativado, mantendo largura e altura constantes.
- Altura inicial e mínima estabelecidas em 800 px.

## v1.0.2 — 16/12/2026

- Aumentada a altura inicial da janela para 820 px e a altura mínima para 800 px, acomodando o novo controle de espaçamento sem cortar os controles inferiores.

## v1.0.1 — 15/12/2026

- Alinhamento do conjunto logo + contador à esquerda do widget, mantendo o crescimento dos dígitos somente para a direita.
- Novo ajuste de espaçamento entre a logo e o número de espectadores, de 0 a 100 px, em passos de 1 px.
- Espaçamento padrão mantido em 10 px para preservar a aparência anterior.

## Versão inicial

- Aplicativo Windows para consultar espectadores da Starvios.
- Widget local para exibição no OBS Studio.
- Personalização visual do contador.
- Integração com a área de notificação do Windows.
- Janela Sobre com os canais do desenvolvedor OldToPlay.
