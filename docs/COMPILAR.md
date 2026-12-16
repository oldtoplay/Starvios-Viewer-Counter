# Desenvolvimento e compilação

## Requisitos

- Windows 10 ou Windows 11.
- Python 3.11 ou versão compatível com as dependências.
- pip atualizado.

O aplicativo utiliza Tkinter (incluído na distribuição padrão do Python para Windows), Pillow e pystray.

## Preparar ambiente

Abra o PowerShell na pasta do projeto e execute:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```

## Executar pelo código-fonte

```powershell
python app\main.py
```

## Compilar com PyInstaller

Na raiz do projeto, execute:

```powershell
pyinstaller --noconfirm --clean --onedir --windowed --icon "assets\starvios.ico" --name "Starvios Viewer Counter" --paths app --add-data "assets;assets" --add-data "widget;widget" app/main.py
```

O resultado será criado em:

```text
dist/Starvios Viewer Counter/
```

Distribua a pasta inteira, não somente o executável. O diretório contém dependências e recursos necessários ao funcionamento. O `config.ini` é criado ao lado do executável na primeira gravação das configurações; não inclua um arquivo pessoal no repositório.

## Cuidados antes de publicar

- Não inclua `.venv/`, `build/`, `dist/`, arquivos `.spec` ou `config.ini` pessoal.
- Não inclua IDs de transmissão, tokens ou outros dados privados.
- Faça uma execução de teste do EXE em uma pasta limpa antes de publicar uma versão.
