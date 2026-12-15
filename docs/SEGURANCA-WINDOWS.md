# Avisos de segurança do Windows

O executável distribuído inicialmente não possui assinatura digital de código. Por isso, ao baixar ou executar o arquivo, o Windows pode exibir uma notificação do Microsoft Defender SmartScreen informando que o aplicativo não é reconhecido ou que o Windows protegeu o computador. Aplicativos novos e sem assinatura ainda não acumularam reputação suficiente.

## Como proceder com segurança

1. Baixe o pacote somente pela seção **Releases** deste repositório.
2. Confira se o nome do arquivo e a versão correspondem à publicação.
3. Leia os avisos do Windows e não prossiga quando houver indicação de ameaça detectada.
4. Se o Windows apresentar apenas o aviso de reputação de aplicativo não reconhecido, decida com cautela se confia na origem do arquivo.

Não desative o Microsoft Defender, o SmartScreen, o Controle Inteligente de Aplicativos (Smart App Control) ou as proteções do navegador para executar o programa. Em alguns computadores, especialmente com Smart App Control em modo de imposição, um aplicativo desconhecido e sem assinatura pode ser bloqueado sem oferecer uma opção individual de liberação. Nesse caso, não tente contornar a proteção: solicite uma versão assinada ao desenvolvedor ou aguarde uma distribuição que atenda aos requisitos de confiança do Windows.

A assinatura digital ajuda a identificar o publicador e pode contribuir para a reputação do aplicativo, mas não garante que todos os avisos desapareçam imediatamente. A reputação também depende do histórico do arquivo e da forma de distribuição.

## Referências oficiais

- [Microsoft Learn — SmartScreen reputation for Windows app developers](https://learn.microsoft.com/windows/apps/package-and-deploy/smartscreen-reputation)
- [Microsoft Learn — Smart App Control overview](https://learn.microsoft.com/pt-br/windows/apps/develop/smart-app-control/overview)
- [Microsoft Support — Controle de Aplicativo e Navegador na Segurança do Windows](https://support.microsoft.com/pt-br/windows/security/windows-security/app-browser-control-in-the-windows-security-app)
