# Starvios Viewer Counter

Aplicativo independente para acompanhar a quantidade de espectadores de uma transmissão na plataforma Starvios e exibir o contador como uma fonte de navegador no OBS Studio.

> **Projeto independente:** não é um produto oficial da Starvios e não possui vínculo, patrocínio ou endosso da plataforma.

> ❤️ **Apoie um streamer e seus projetos**
>
> Se o Starvios Viewer Counter é útil para suas lives, considere apoiar o trabalho do **OldToPlay**. Sua contribuição voluntária ajuda a manter este projeto e desenvolver novas ferramentas gratuitas para a comunidade.
>
> **[Apoiar via Pix no LivePix](https://livepix.gg/oldtoplay)**

## Recursos

- Consulta da quantidade de espectadores da transmissão configurada.
- Atualização periódica do contador.
- Widget local para uso no OBS Studio como fonte de navegador.
- Personalização da família e do tamanho da fonte, cor do texto, plano de fundo, exibição e tamanho do logotipo e espaçamento entre a logo e o contador.
- Widget alinhado à esquerda: o número de espectadores cresce somente para a direita, sem deslocar a logo ou o primeiro dígito.
- Aplicativo Windows com área de notificação (system tray) e botões com cantos arredondados.
- Versão atual exibida na própria janela do aplicativo.
- Verificação automática de novas versões publicadas no GitHub; quando houver atualização, a janela mostra a versão disponível e um botão para abrir a página de downloads.
- Configurações persistidas localmente em `config.ini`.

## Como utilizar (Windows)

1. Baixe o pacote ZIP na seção **Releases** deste repositório.
2. Extraia todo o conteúdo para uma pasta de sua preferência.
3. Execute `Starvios Viewer Counter.exe`.
4. Informe o ID da transmissão no campo correspondente e clique em **Testar conexão**.
5. Ajuste a aparência do contador e as opções do widget.
6. Mantenha o aplicativo aberto enquanto utilizar o contador no OBS.

O pacote compilado é destinado a usuários Windows e não exige instalação separada do Python. **Não execute o EXE isoladamente da pasta do pacote**: os arquivos e diretórios distribuídos junto ao executável são necessários.

**Sobre o arquivo `config.ini`:** ele não é incluído no ZIP de distribuição. Na primeira execução sem esse arquivo, o aplicativo usa as configurações padrão e continua funcionando normalmente. Ao clicar em **SALVAR CONFIGURAÇÕES** (ou iniciar o servidor), o arquivo é criado ao lado do executável.

Ao atualizar, extraia os arquivos novos na mesma pasta da versão anterior: como o ZIP não contém `config.ini`, suas preferências e o ID da transmissão permanecem intactos. Se preferir instalar em outra pasta, copie seu `config.ini` atual para essa nova pasta, ao lado do executável.

## Configurar no OBS Studio

1. Abra o OBS Studio e escolha a cena desejada.
2. Em **Fontes**, clique em **+** e selecione **Navegador (Browser)**.
3. Dê um nome à fonte, por exemplo, `Starvios Viewer Counter`.
4. No campo URL, informe `http://127.0.0.1:8766/`.
5. Ajuste a largura e a altura conforme o espaço reservado ao contador.
6. Confirme em **OK**.

O aplicativo precisa estar aberto e o servidor local ativo para que a fonte funcione. As alterações de aparência são lidas pelo widget a partir do aplicativo.

## STREAM_ID: atenção à estabilidade

> **IMPORTANTE — A transmissão precisa estar ONLINE para obter o ID.**
>
> Antes de procurar o valor `_stream`, inicie a live na Starvios e mantenha a transmissão online. É durante a transmissão ao vivo que a página gera a requisição usada para localizar esse identificador. Com a live offline, essa informação pode não estar disponível.
>
> Na aba **Payload**, procure um campo semelhante a `"_stream": "a8f3k2p9-mx7q-r4t6-v1bn-c5d8e2h9j0k3"`. **ATENÇÃO: esse código é fictício e serve apenas como exemplo visual. Não copie esse valor.** Copie somente o código que aparecer na sua própria requisição, sem as aspas. Veja o exemplo visual no guia [Como obter o ID da transmissão](docs/COMO-OBTER-ID.md).

O identificador informado no aplicativo corresponde ao parâmetro técnico `_stream` utilizado pela consulta de espectadores. Não foi possível confirmar se esse valor é permanente por canal ou se está associado a cada transmissão ou a outro identificador interno da plataforma. Portanto, **não há garantia de que ele permaneça igual no futuro**.

Se o contador deixar de atualizar, consulte novamente as informações técnicas da transmissão ao vivo na Starvios, confira o identificador vigente, atualize-o no aplicativo e teste a conexão. Consulte também o guia [Como obter o ID da transmissão](docs/COMO-OBTER-ID.md).

## Segurança do Windows

Como o aplicativo é distribuído inicialmente sem assinatura digital de código, o Windows pode exibir avisos do SmartScreen ou do Microsoft Defender ao baixar ou executar o programa. Isso pode ocorrer com aplicativos novos que ainda não possuem reputação estabelecida.

Baixe os arquivos somente pela seção **Releases** deste repositório e confira se o nome do arquivo corresponde ao publicado aqui. Não desative o Defender, o SmartScreen ou outros recursos de segurança para executar o aplicativo. Se o Windows bloquear a execução, interrompa-a e verifique a origem e a integridade do arquivo. Um aviso não deve ser ignorado automaticamente.

## Privacidade e funcionamento

- O aplicativo consulta a API utilizada pela plataforma Starvios para obter o número de espectadores.
- O widget OBS é servido localmente pelo próprio aplicativo, por padrão em `http://127.0.0.1:8766/`.
- O arquivo `config.ini` armazena localmente o ID da transmissão e as preferências visuais.
- Na inicialização, o aplicativo consulta os metadados públicos da última Release no GitHub para verificar se existe uma versão mais recente. Essa consulta não envia o ID da transmissão nem as configurações locais.
- Não publique seu `config.ini` pessoal: ele pode conter identificadores associados à sua transmissão.

## Código-fonte e desenvolvimento

O código-fonte está organizado em `app/`, os recursos visuais em `assets/` e o widget em `widget/`. A compilação do executável é feita com Python e PyInstaller. Consulte [docs/COMPILAR.md](docs/COMPILAR.md) para instruções de desenvolvimento e compilação.

## Solução de problemas

**O contador não atualiza**
- Verifique se a transmissão está ao vivo.
- Confira o STREAM_ID configurado e clique em **Testar conexão**.
- Verifique se o aplicativo continua aberto e se o servidor OBS está ativo.

**A fonte do OBS fica vazia**
- Confirme que a URL da fonte é `http://127.0.0.1:8766/`.
- Abra o aplicativo antes de iniciar a fonte.
- Verifique se a porta configurada no aplicativo corresponde à URL usada no OBS.

**Aparece um aviso do Windows**
- Confira se o download veio da seção Releases deste repositório.
- Não desative os recursos de segurança do Windows para contornar o aviso.

## Desenvolvido por

**OldToPlay**

- https://starvios.com/oldtoplay
- https://twitch.tv/oldtoplay
- https://kick.com/oldtoplay
- https://youtube.com/@oldtoplay
- https://tiktok.com/@oldtoplay

## Compilação e publicação de versões

O repositório inclui uma automação do GitHub Actions para gerar o pacote ZIP completo e um EXE standalone. Antes da primeira publicação, gere uma compilação de teste, valide os dois pacotes e só então publique a Release. Consulte [Como gerar pacotes e publicar uma versão](docs/PUBLICAR-RELEASE.md).

## Licença

Este projeto é distribuído sob a licença MIT. Consulte o arquivo [LICENSE](LICENSE).

## Aviso sobre a plataforma

Starvios Viewer Counter é um projeto independente. Starvios é uma plataforma de terceiros; nomes e marcas pertencem aos respectivos titulares. Este projeto pode depender de endpoints ou identificadores internos da plataforma, que podem mudar sem aviso e afetar o funcionamento do aplicativo.
