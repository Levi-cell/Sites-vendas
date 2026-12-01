"""Validação do cadastro e das opções de agendamento dos salões."""
from .validacao import exigir_textos, validar_arquivo, validar_whatsapp


def validar_salao(dados, pasta, midias=None):
    exigir_textos(dados, "site", "name")
    if dados.get("layout") == "portfolio-de-cortes":
        exigir_textos(dados, "site", "instagram catalogo endereco foto perfil whatsapp")
        for campo in ("foto", "perfil"):
            validar_arquivo(pasta, campo, dados[campo], midias)
        for grupo, campos in (("cortes", "nome descricao galeria mensagem"), ("horarios", "dias periodo")):
            if not isinstance(dados.get(grupo), list) or not dados[grupo]:
                raise ValueError(f"{grupo} deve conter pelo menos um item")
            for indice, item in enumerate(dados[grupo]):
                exigir_textos(item, f"{grupo}[{indice}]", campos)
        validar_whatsapp(dados)
        return
    if dados.get("layout") == "servicos-e-cursos":
        exigir_textos(dados, "site", "instagram mapa endereco horarios whatsapp_oficial foto perfil")
        for campo in ("foto", "perfil"):
            validar_arquivo(pasta, campo, dados[campo], midias)
        validar_whatsapp(dados)
        return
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
        exigir_textos(dados.get(nome), nome, campos)
    validar_arquivo(pasta, "brand.logo", dados["brand"]["logo"], midias)
    if "stylesheet" in dados["brand"]:
        validar_arquivo(pasta, "brand.stylesheet", dados["brand"]["stylesheet"], midias)
    for secao in ("hero", "gallery"):
        foto = dados[secao].get("image")
        exigir_textos(foto, f"{secao}.image", "path alt caption")
        validar_arquivo(pasta, f"{secao}.image.path", foto["path"], midias)
        for dimensao in ("width", "height"):
            medida = foto.get(dimensao)
            if type(medida) is not int or medida < 1:
                raise ValueError(f"{secao}.image.{dimensao} deve ser um inteiro positivo")
    booking = dados["booking"]
    exigir_textos(booking.get("messages"), "booking.messages", "with_contact opening reference copied manual_copy")
    colecoes = (
        ("services", dados.get("services"), "name title description cta"),
        ("booking.periods", booking.get("periods"), "label"),
        ("booking.references", booking.get("references"), "label"),
    )
    for campo, itens, campos_texto in colecoes:
        if not isinstance(itens, list) or not itens:
            raise ValueError(f"{campo} deve ser uma lista com pelo menos uma opção")
        for i, item in enumerate(itens):
            exigir_textos(item, f"{campo}[{i}]", campos_texto)
            if campo != "services" and not isinstance(item.get("value"), str):
                raise ValueError(f"{campo}[{i}].value deve ser um texto, que pode ser vazio")
    validar_whatsapp(dados)
