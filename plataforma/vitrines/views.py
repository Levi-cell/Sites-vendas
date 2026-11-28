from collections.abc import Mapping

from django.conf import settings
from django.http import Http404
from django.http.request import split_domain_port
from django.shortcuts import render
from django.views.decorators.http import require_safe

from .confeitarias import contexto_encomenda


def _contexto(valor):
    # O template pode usar json_script, que precisa dos tipos nativos de JSON.
    if isinstance(valor, Mapping):
        return {chave: _contexto(item) for chave, item in valor.items()}
    if isinstance(valor, tuple):
        return [_contexto(item) for item in valor]
    return valor


@require_safe
def inicio(request):
    dominio, _ = split_domain_port(request.get_host())
    site = settings.VITRINES.por_dominio.get(dominio)
    if site is None:
        raise Http404("Site não encontrado.")
    contexto = {"site": _contexto(site)}
    if site["template"] == "confeitarias/inicio.html":
        contexto.update(contexto_encomenda(site, request.GET))
    return render(request, site["template"], contexto)
