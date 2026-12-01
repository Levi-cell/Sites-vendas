import re
from pathlib import Path, PurePosixPath


def exigir_textos(objeto, caminho, campos):
    if not isinstance(objeto, dict):
        raise ValueError(f"{caminho} deve ser um objeto")
    for campo in campos.split():
        valor = objeto.get(campo)
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"{caminho}.{campo} deve conter texto")


def validar_arquivo(pasta: Path, campo, valor, midias: Path | None = None):
    if not isinstance(valor, str) or "\\" in valor:
        raise ValueError(f"{campo} deve indicar um arquivo da marca")
    relativo = PurePosixPath(valor)
    if len(relativo.parts) < 2 or relativo.parts[0] != pasta.name or ".." in relativo.parts:
        raise ValueError(f"{campo} deve ficar em {pasta.name}/")
    # Mesma precedência usada pelo Django na coleta e na busca dos estáticos.
    for raiz in (midias, pasta / "static" / pasta.name):
        if raiz is None:
            continue
        arquivo = raiz.joinpath(*relativo.parts[1:]).resolve()
        if not arquivo.is_relative_to(raiz.resolve()):
            break
        if arquivo.is_file():
            return
    raise ValueError(f"{campo}: arquivo da marca ausente ou fora do diretório: {valor!r}")


def validar_whatsapp(dados):
    telefone = dados.get("whatsapp")
    if not isinstance(telefone, str) or (telefone != "" and not re.fullmatch(r"[1-9][0-9]{7,14}", telefone)):
        raise ValueError("whatsapp deve ser vazio ou conter de 8 a 15 dígitos internacionais, sem +")
