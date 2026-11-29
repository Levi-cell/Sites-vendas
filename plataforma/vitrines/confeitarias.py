from urllib.parse import urlencode

from django import forms
from django.utils import timezone

from .validacao import exigir_textos, validar_arquivo, validar_whatsapp


def validar_confeitaria(dados, pasta, midias=None):
    exigir_textos(dados, "site", "name title description hero_title hero_intro photo photo_alt recipes")
    validar_arquivo(pasta, "photo", dados["photo"], midias)
    validar_arquivo(pasta, "recipes", dados["recipes"], midias)
    validar_whatsapp(dados)
    produtos = dados.get("products")
    if not isinstance(produtos, list) or not produtos:
        raise ValueError("products deve conter pelo menos um produto")
    nomes = set()
    for produto in produtos:
        exigir_textos(produto, "products", "name description")
        if produto["name"] in nomes:
            raise ValueError("products contém nomes repetidos")
        nomes.add(produto["name"])
    tamanhos = dados.get("sizes")
    if not isinstance(tamanhos, list) or not tamanhos or not all(isinstance(x, str) and x.strip() for x in tamanhos):
        raise ValueError("sizes deve listar os tamanhos disponíveis")


class Pedido(forms.Form):
    produto = forms.ChoiceField(label="Sabor")
    tamanho = forms.ChoiceField(label="Tamanho")
    data = forms.DateField(label="Data desejada", input_formats=["%Y-%m-%d"],
                           widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}))

    def __init__(self, site, data=None):
        super().__init__(data, label_suffix="")
        self.fields["produto"].choices = [(p["name"], p["name"]) for p in site["products"]]
        self.fields["tamanho"].choices = [(t, t) for t in site["sizes"]]
        self.fields["data"].widget.attrs["min"] = timezone.localdate().isoformat()

    def clean_data(self):
        dia = self.cleaned_data["data"]
        if dia < timezone.localdate():
            raise forms.ValidationError("Escolha hoje ou uma data futura.")
        return dia


def contexto_encomenda(site, opcoes):
    consulta = any(campo in opcoes for campo in Pedido.base_fields)
    pedido = Pedido(site, opcoes if consulta else None)
    contexto = {"pedido": pedido}
    if pedido.is_bound and pedido.is_valid():
        dados = pedido.cleaned_data
        data = dados["data"].strftime("%d/%m/%Y")
        mensagem = (f"Olá! Gostaria de encomendar o bolo {dados['produto']}, "
                    f"tamanho {dados['tamanho']}, para {data}. Poderiam confirmar o valor e a disponibilidade?")
        contexto.update(mensagem=mensagem, link_whatsapp=f"https://wa.me/{site['whatsapp']}?{urlencode({'text': mensagem})}")
    return contexto
