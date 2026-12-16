# Como obter o ID da transmissão (_stream)

O aplicativo consulta a quantidade de espectadores usando um identificador técnico enviado pela página da transmissão à API da Starvios. No desenvolvimento, a chamada observada utilizava o endpoint RPC `collaboration_viewer_count` e enviava o campo `_stream` no corpo da requisição.

> **IMPORTANTE — A transmissão precisa estar ONLINE para obter o ID.**
>
> Inicie a live na Starvios antes de seguir este procedimento e mantenha-a online enquanto localiza o campo `_stream`. A requisição usada para identificar esse valor é gerada pela página da transmissão ao vivo. Com a live offline, a requisição ou o campo necessário pode não estar disponível.

## Consultar pelo navegador

1. Inicie a transmissão e confirme que ela está **ONLINE**. Em seguida, abra a página do canal na Starvios.
2. Abra as ferramentas de desenvolvedor do navegador (geralmente `F12`).
3. Acesse a aba **Network / Rede**.
4. Selecione o filtro **Fetch/XHR** para exibir requisições feitas pela página.
5. Atualize a página da transmissão, se necessário, e procure uma requisição relacionada a `collaboration_viewer_count`.
6. Selecione a requisição do tipo POST e abra a seção **Payload** (ou **Request**).
7. Localize o campo `_stream`. Copie somente o valor associado a esse campo.
8. Cole o valor no campo **ID da transmissão (_stream)** do Starvios Viewer Counter e clique em **TESTAR CONEXÃO**.

Na seção **Payload**, o campo pode aparecer em um trecho semelhante a este:

```json
{
  "_stream": "a8f3k2p9-mx7q-r4t6-v1bn-c5d8e2h9j0k3"
}
```

> **ATENÇÃO: este código é fictício!** `a8f3k2p9-mx7q-r4t6-v1bn-c5d8e2h9j0k3` foi inventado somente para mostrar como um ID pode aparecer: uma sequência de letras minúsculas e números entre aspas, separada por hífens no formato 8-4-4-4-12. **Não copie esse exemplo**, pois ele não corresponde à sua transmissão. Na sua requisição, copie apenas o código que aparecer ao lado de `_stream`, sem copiar o nome do campo nem as aspas. O Payload pode conter outros campos; procure especificamente por `_stream`.

Os nomes das abas e a apresentação dos dados podem variar entre navegadores. O identificador deve ser obtido da requisição da transmissão ao vivo; não use a URL pública do canal como se fosse o ID.

## Importante: estabilidade do STREAM_ID

Não há garantia de que esse identificador seja permanente. Durante o desenvolvimento, não foi possível confirmar se o `STREAM_ID` é fixo por streamer/canal ou se está vinculado à chave de transmissão ou a outro identificador interno da plataforma.

Se o contador ou o widget deixar de funcionar:

1. Acesse novamente o canal na Starvios enquanto estiver ao vivo.
2. Repita a verificação no painel Network / Rede.
3. Copie o valor atual do campo `_stream`.
4. Atualize o identificador no aplicativo.
5. Clique em **TESTAR CONEXÃO** para verificar se a consulta voltou a funcionar.

Essa alteração pode decorrer de mudanças internas da plataforma e não necessariamente de um defeito no aplicativo.
