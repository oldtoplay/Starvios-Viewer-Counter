# Starvios Viewer Counter v1.0.8

Esta versão aplica o logotipo S da Starvios como ícone do aplicativo Windows.

## Alterações

- Adicionado `assets/starvios.ico`, criado a partir do mesmo logotipo S já usado no System Tray, com diferentes resoluções e fundo transparente.
- O ícone é incorporado ao executável standalone e ao executável incluído no pacote ZIP.
- A janela principal e a barra de tarefas também usam o mesmo ícone.
- Mantida a janela Sobre ampliada para 390 × 380 px, com espaço inferior suficiente para o botão FECHAR.
- Mantidos os botões arredondados e a verificação automática de novas versões da versão 1.0.5.

## Recursos preservados

- Botões de ação com cantos discretamente arredondados, usando um único contorno contínuo.
- Identificação da versão no subtítulo: VIEWER COUNTER - VER 1.0.8.
- Verificação automática da última Release pública do GitHub durante a inicialização.
- Quando há uma versão mais recente, aparece o aviso "(Nova versão X.Y.Z disponível)" e o botão VISUALIZAR, que abre a página da Release.
- Se não houver atualização ou a consulta falhar, o aviso e o botão não são exibidos.
- A verificação ocorre em segundo plano e não interfere na inicialização.
- O ZIP de distribuição não inclui mais um config.ini padrão.
- O aplicativo funciona normalmente sem config.ini, usando valores padrão; o arquivo é criado ao salvar as configurações.
- Ao extrair a atualização na mesma pasta, o config.ini existente não é substituído.
- Mantido o tamanho fixo da janela em 700 × 800 px.

## Recursos

- Aplicativo Windows independente para consultar a quantidade de espectadores de uma transmissão Starvios.
- Widget local para uso como fonte de navegador no OBS Studio.
- Atualização automática do contador a cada 10 segundos.
- Personalização de fonte, tamanho, cor do texto, plano de fundo, exibição e tamanho do logotipo e espaçamento entre a logo e o contador.
- Alinhamento do widget à esquerda: a logo e o primeiro dígito permanecem fixos enquanto o número cresce somente para a direita.
- Ajuste do espaço entre a logo e o contador de 0 a 100 px, em passos de 1 px (padrão: 10 px).
- Servidor local para o OBS, com controle pela janela e pela bandeja do Windows.
- Janela Sobre com os canais do desenvolvedor OldToPlay.
- Layout compacto com contador e acesso à janela Sobre na lateral dos controles.

## Downloads

- **ZIP Windows x64:** aplicativo completo, incluindo a pasta `_internal` e recursos. Extraia a pasta inteira antes de executar.
- **EXE standalone:** versão em executável único.

## Primeiros passos

1. Baixe e extraia o ZIP, ou baixe o EXE standalone.
2. Execute o aplicativo.
3. Obtenha o identificador atual `_stream` da transmissão ao vivo e informe-o no aplicativo.
4. Clique em **TESTAR CONEXÃO**.
5. Para usar no OBS Studio, inicie o servidor e adicione uma fonte **Navegador** com a URL `http://127.0.0.1:8766/`.

## Compatibilidade e segurança

- Distribuição compilada para Windows x64.
- Não é necessário instalar Python para utilizar os pacotes compilados.
- O executável não possui assinatura digital de código; o Windows pode exibir avisos de reputação para aplicativos novos. Baixe somente desta Release e não desative os recursos de segurança do Windows.

## Observação sobre o STREAM_ID

Não há garantia de que o identificador `_stream` seja permanente. Se o contador deixar de funcionar, consulte novamente a transmissão ao vivo na Starvios e verifique o valor atual. Veja o guia [Como obter o ID da transmissão](COMO-OBTER-ID.md).

## Projeto independente

Starvios Viewer Counter é um projeto independente, desenvolvido por OldToPlay. Não é um produto oficial da plataforma Starvios nem possui vínculo, patrocínio ou endosso dela.

## Licença

Distribuído sob a licença MIT. Consulte o arquivo `LICENSE` na raiz do repositório.
