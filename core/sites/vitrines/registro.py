import ipaddress
import json
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType

from django.core.exceptions import ImproperlyConfigured

from .confeitarias import validar_confeitaria
from .saloes import validar_salao

SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
ROTULO_DNS = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
TEMPLATE = re.compile(r"(?:[a-zA-Z0-9_-]+/)+[a-zA-Z0-9_-]+\.html")
HOSTS_LOCAIS = ("localhost", "127.0.0.1", "[::1]")
TEMPLATES_ANTERIORES = {
    "saloes/inicio.html": "saloes/fiodesol/inicio.html",
    "confeitarias/inicio.html": "confeitarias/mesa-de-amora/inicio.html",
}


@dataclass(frozen=True, slots=True)
class Registro:
    por_slug: Mapping
    por_dominio: Mapping
    diretorios_estaticos: tuple[Path | tuple[str, Path], ...]


def _dominio(valor):
    if not isinstance(valor, str):
        raise ValueError("cada domínio deve ser um texto")
    nome = valor.strip().removesuffix(".").encode("idna").decode("ascii").lower()
    partes = nome.split(".")
    if (len(nome) > 253 or len(partes) < 2 or partes[-1] == "localhost"
            or not all(ROTULO_DNS.fullmatch(parte) for parte in partes)):
        raise ValueError(f"domínio inválido: {valor!r}; informe apenas o nome DNS")
    try:
        ipaddress.ip_address(nome)
    except ValueError:
        return nome
    raise ValueError(f"use um nome DNS no lugar do endereço IP: {valor!r}")


def _sem_chaves_repetidas(pares):
    dados = {}
    for chave, valor in pares:
        if chave in dados:
            raise ValueError(f"chave JSON repetida: {chave!r}")
        dados[chave] = valor
    return dados


def _congelar(valor):
    if isinstance(valor, dict):
        return MappingProxyType({chave: _congelar(item) for chave, item in valor.items()})
    if isinstance(valor, list):
        return tuple(_congelar(item) for item in valor)
    return valor


def _pastas_de_marcas(raiz):
    for grupo in sorted(raiz.iterdir()):
        if not grupo.is_dir() or grupo.name.startswith("."):
            continue
        if (grupo / "site.json").is_file():
            yield grupo  # Cadastro plano de versões anteriores.
            continue
        if not SLUG.fullmatch(grupo.name):
            raise ImproperlyConfigured(f"Nome de nicho inválido: {grupo}")
        for marca in sorted(grupo.iterdir()):
            if marca.is_dir() and not marca.name.startswith("."):
                yield marca


def carregar_registro(raiz: Path, *, raiz_midias: Path | None = None, debug=False, site_local=None):
    """Carrega todas as marcas uma vez; um arquivo inválido impede a publicação."""
    if not raiz.is_dir():
        raise ImproperlyConfigured(f"Diretório de sites ausente: {raiz}")
    por_slug = {}
    por_dominio = {}
    diretorios_estaticos = []
    for pasta in _pastas_de_marcas(raiz):
        arquivo = pasta / "site.json"
        try:
            dados = json.loads(arquivo.read_text(encoding="utf-8-sig"), object_pairs_hook=_sem_chaves_repetidas)
            if not isinstance(dados, dict):
                raise ValueError("o documento deve ser um objeto JSON")
            slug = dados.get("slug")
            if slug != pasta.name or not SLUG.fullmatch(pasta.name):
                raise ValueError("slug deve ser igual ao nome da pasta, com letras minúsculas, números ou hífens")
            if slug in {"saloes", "confeitarias"} or (raiz.parent / "static" / slug).exists():
                raise ValueError(f"slug {slug!r} reservado para arquivos estáticos compartilhados")
            if slug in por_slug:
                raise ValueError(f"slug {slug!r} já utilizado por outra marca")
            template = dados.get("template")
            if not isinstance(template, str) or not TEMPLATE.fullmatch(template):
                raise ValueError("template deve ser um caminho relativo, como saloes/fiodesol/inicio.html")
            dados["template"] = TEMPLATES_ANTERIORES.get(template, template)
            dados["nicho"] = template.split("/", 1)[0]
            if not isinstance(dados.get("domains"), list) or not dados["domains"]:
                raise ValueError("domains deve ser uma lista com pelo menos um domínio")
            dados["domains"] = [_dominio(nome) for nome in dados["domains"]]
            midias = raiz_midias / pasta.relative_to(raiz) if raiz_midias is not None else None
            if dados["nicho"] == "saloes":
                validar_salao(dados, pasta, midias)
            elif dados["nicho"] == "confeitarias":
                validar_confeitaria(dados, pasta, midias)
            site = _congelar(dados)
            for dominio in site["domains"]:
                if dominio in por_dominio:
                    raise ValueError(f"domínio {dominio!r} já atribuído a {por_dominio[dominio]['slug']!r}")
                por_dominio[dominio] = site
            estaticos = pasta / "static"
            if estaticos.exists() and any(entrada.name != slug or not entrada.is_dir() for entrada in estaticos.iterdir()):
                raise ValueError(f"arquivos da marca devem ficar em static/{slug}/")
            if midias is not None and midias.is_dir():
                # O prefixo preserva /static/<marca>/ nas URLs já distribuídas.
                diretorios_estaticos.append((slug, midias))
            if estaticos.is_dir():
                diretorios_estaticos.append(estaticos)
            por_slug[slug] = site
        except (OSError, ValueError) as erro:
            raise ImproperlyConfigured(f"{arquivo}: {erro}") from erro
    if not por_slug:
        raise ImproperlyConfigured(f"Nenhum site cadastrado em {raiz}")
    if debug and site_local:
        if site_local not in por_slug:
            raise ImproperlyConfigured(f"DJANGO_DEV_SITE não corresponde a um site cadastrado: {site_local!r}")
        por_dominio.update({host: por_slug[site_local] for host in HOSTS_LOCAIS})
    return Registro(MappingProxyType(por_slug), MappingProxyType(por_dominio), tuple(diretorios_estaticos))
