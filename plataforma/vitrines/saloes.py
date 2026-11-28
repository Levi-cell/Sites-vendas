"""Campos que a página saloes/inicio.html e seu botão de contato utilizam."""
import re
from pathlib import Path, PurePosixPath


def _textos(objeto, caminho, campos):
    if not isinstance(objeto, dict):
        raise ValueError(f"{caminho} deve ser um objeto")
    for campo in campos.split():
        valor = objeto.get(campo)
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"{caminho}.{campo} deve conter texto")


def _asset(pasta: Path, campo, valor):
    if not isinstance(valor, str) or "\\" in valor:
        raise ValueError(f"{campo} deve indicar um arquivo da marca")
    relativo = PurePosixPath(valor)
    if len(relativo.parts) < 2 or relativo.parts[0] != pasta.name or ".." in relativo.parts:
        raise ValueError(f"{campo} deve ficar em {pasta.name}/")
    raiz = (pasta / "static" / pasta.name).resolve()
    arquivo = (pasta / "static" / Path(*relativo.parts)).resolve()
    if not arquivo.is_relative_to(raiz) or not arquivo.is_file():
        raise ValueError(f"{campo}: arquivo da marca ausente ou fora do diretório: {valor!r}")


def validar_salao(dados, pasta):
    _textos(dados, "site", "name")
    secoes = {
        "meta": "language title description robots theme_color",
        "brand": "wordmark logo home_label",
        "navigation": "skip label services gallery cta",
        "hero": "kicker title emphasis description cta services_link",
        "services_section": "kicker title",
        "gallery": "kicker title emphasis description cta",
        "footer": "note",
        "booking": (
            "kicker close_label title description service_label period_label reference_label "
            "optional_label preview_label copy_label share_label new_tab_label"
        ),
    }
    for nome, campos in secoes.items():
        _textos(dados.get(nome), nome, campos)
    _asset(pasta, "brand.logo", dados["brand"]["logo"])
    if "stylesheet" in dados["brand"]:
        _asset(pasta, "brand.stylesheet", dados["brand"]["stylesheet"])
    for secao in ("hero", "gallery"):
        foto = dados[secao].get("image")
        _textos(foto, f"{secao}.image", "path alt caption")
        _asset(pasta, f"{secao}.image.path", foto["path"])
        for dimensao in ("width", "height"):
            medida = foto.get(dimensao)
            if type(medida) is not int or medida < 1:
                raise ValueError(f"{secao}.image.{dimensao} deve ser um inteiro positivo")
    booking = dados["booking"]
    _textos(booking.get("messages"), "booking.messages", "with_contact opening reference copied manual_copy")
    colecoes = (
        ("services", dados.get("services"), "name title description cta"),
        ("booking.periods", booking.get("periods"), "label"),
        ("booking.references", booking.get("references"), "label"),
    )
    for campo, itens, campos_texto in colecoes:
        if not isinstance(itens, list) or not itens:
            raise ValueError(f"{campo} deve ser uma lista com pelo menos uma opção")
        for i, item in enumerate(itens):
            _textos(item, f"{campo}[{i}]", campos_texto)
            if campo != "services" and not isinstance(item.get("value"), str):
                raise ValueError(f"{campo}[{i}].value deve ser um texto, que pode ser vazio")
    telefone = dados.get("whatsapp")
    if not isinstance(telefone, str) or (telefone != "" and not re.fullmatch(r"[1-9][0-9]{7,14}", telefone)):
        raise ValueError("whatsapp deve ser vazio ou conter de 8 a 15 dígitos internacionais, sem +")
