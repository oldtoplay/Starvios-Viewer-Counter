import json
import urllib.request
import urllib.error


API_URL = (
    "https://c--b224ae7e-2c20-4721-8651-3cbcdcca2f78-prod."
    "lovable.cloud/rest/v1/rpc/collaboration_viewer_count"
)

# Chave publicável fornecida pelo backend da plataforma.
API_KEY = "sb_publishable_4lF1QyQhWOUE1Pw3rWBwEw_bVmkAxm6"


def get_viewer_count(stream_id):
    """
    Consulta a quantidade de espectadores de uma transmissão Starvios.
    Retorna um número inteiro ou gera uma exceção em caso de erro.
    """
    if not stream_id or not stream_id.strip():
        raise ValueError("Informe o ID da transmissão.")

    payload = json.dumps({
        "_stream": stream_id.strip()
    }).encode("utf-8")

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "apikey": API_KEY,
        "Origin": "https://starvios.com",
        "Referer": "https://starvios.com/",
        "User-Agent": "Mozilla/5.0"
    }

    request = urllib.request.Request(
        API_URL,
        data=payload,
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            result = json.loads(response.read().decode("utf-8"))

        if isinstance(result, bool) or not isinstance(result, (int, float)):
            raise ValueError("A API retornou uma resposta inesperada.")

        return int(result)

    except urllib.error.HTTPError as error:
        raise RuntimeError(
            f"Erro HTTP {error.code}: {error.reason}"
        ) from error

    except urllib.error.URLError as error:
        raise RuntimeError(
            f"Falha de conexão: {error.reason}"
        ) from error
