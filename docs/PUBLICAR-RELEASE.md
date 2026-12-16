# Gerar pacotes e publicar uma versão

O repositório possui uma automação do GitHub Actions que compila o aplicativo no Windows e prepara dois arquivos:

- `Starvios-Viewer-Counter-Windows-x64.zip`: pacote completo no modo **onedir**.
- `Starvios-Viewer-Counter-Standalone.exe`: executável independente no modo **onefile**.

## 1. Gerar uma compilação de teste

1. Abra a aba **Actions** deste repositório.
2. Selecione **Build and publish Windows release**.
3. Clique em **Run workflow**.
4. Informe a versão, inicialmente `1.0.0`.
5. Mantenha **Publicar oficialmente uma Release após a compilação?** desmarcado.
6. Clique em **Run workflow**.

Quando a execução terminar com sucesso, abra a execução e baixe o artefato **Starvios-Viewer-Counter-Windows-test**.

## 2. Testar os pacotes

Extraia o ZIP e teste a pasta completa. Também teste o EXE standalone separadamente.

Verifique pelo menos:

- A janela principal abre normalmente.
- O botão **SOBRE** abre a janela com OldToPlay e os cinco links.
- Os links abrem no navegador padrão.
- O teste de conexão funciona com um STREAM_ID válido.
- O servidor local inicia e o widget abre em `http://127.0.0.1:8766/`.
- A fonte de navegador funciona no OBS.
- Minimizar para a bandeja, restaurar e sair continuam funcionando.
- O ZIP de distribuição não contém `config.ini`.
- Uma instalação limpa abre com valores padrão e cria `config.ini` ao salvar as configurações.
- A verificação de novas versões consulta a API pública de Releases do GitHub em segundo plano e não envia dados locais.
- Extraia uma atualização na mesma pasta e confirme que um `config.ini` existente não foi removido ou substituído.
- As configurações são gravadas localmente e não dependem de um arquivo pessoal incluído no pacote.

## 3. Publicar a Release

Somente depois de testar os dois pacotes:

1. Abra novamente **Actions → Build and publish Windows release → Run workflow**.
2. Informe a mesma versão testada, por exemplo `1.0.0`.
3. Marque **Publicar oficialmente uma Release após a compilação?**.
4. Clique em **Run workflow**.

A automação compilará novamente os dois pacotes e criará uma Release com os dois arquivos anexados. A publicação utiliza o token automático do GitHub Actions com permissão de escrita em conteúdos do repositório.

## Próximas versões

Use uma nova versão para cada atualização, por exemplo `1.0.4`, `1.1.0` ou `2.0.0`. Não reutilize uma tag já publicada.

Também é possível publicar criando e enviando uma tag Git com o formato `vMAJOR.MINOR.PATCH`; tags iniciadas por `v` acionam a mesma automação.
