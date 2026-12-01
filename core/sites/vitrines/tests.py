import json
import tempfile
from copy import deepcopy
from datetime import timedelta
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from django.conf import settings
from django.contrib.staticfiles import finders
from django.core.management import call_command
from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase, override_settings
from django.utils import timezone

from .apps import verificar_templates
from .registro import carregar_registro


class RegistroTests(SimpleTestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.raiz = Path(temp.name)

    def site(self, pasta, dominios, **mudancas):
        caminho = self.raiz / pasta
        caminho.mkdir(exist_ok=True)
        dados = {
            "slug": pasta,
            "domains": dominios,
            "template": "testes/inicio.html",
            "perfil": {"rotulo": pasta, "servicos": ["Corte"]},
            **mudancas,
        }
        (caminho / "site.json").write_text(json.dumps(dados), encoding="utf-8")
        return caminho

    def test_dominio_idn_normalizado_e_cache_imutavel(self):
        self.site("jardim", ["SALÃO.Example.", "www.exemplo.com"])
        registro = carregar_registro(self.raiz)
        site = registro.por_dominio["xn--salo-ioa.example"]
        self.assertIs(site, registro.por_slug["jardim"])
        self.assertIs(site, registro.por_dominio["www.exemplo.com"])
        self.assertIsInstance(site["perfil"]["servicos"], tuple)
        with self.assertRaises(TypeError):
            site["perfil"]["rotulo"] = "outra marca"
        with self.assertRaises(TypeError):
            registro.por_dominio["invasor.example"] = site

    def test_colisao_entre_marcas_apos_normalizar(self):
        self.site("sol", ["Vitrine.Example"])
        self.site("lua", ["vitrine.example."])
        with self.assertRaisesRegex(ImproperlyConfigured, "já atribuído"):
            carregar_registro(self.raiz)

    def test_entradas_invalidas_falham_com_caminho_do_json(self):
        for alteracao in [
            {"slug": "outra"},
            {"domains": ["example.com:8080"]},
            {"domains": ["*.example.com"]},
            {"domains": ["localhost"]},
            {"domains": ["127.0.0.1"]},
            {"domains": []},
            {"template": "../segredo.html"},
        ]:
            with self.subTest(alteracao=alteracao):
                dados = {"domains": ["certo.example"], **alteracao}
                self.site("marca", dados.pop("domains"), **dados)
                with self.assertRaisesRegex(ImproperlyConfigured, r"site\.json"):
                    carregar_registro(self.raiz)

    def test_arquivo_incompleto_ou_assets_sem_namespace(self):
        pasta = self.site("sol", ["sol.example"])
        (pasta / "static").mkdir()
        (pasta / "static" / "foto.webp").touch()
        with self.assertRaisesRegex(ImproperlyConfigured, "static/sol/"):
            carregar_registro(self.raiz)
        (pasta / "site.json").unlink()
        with self.assertRaisesRegex(ImproperlyConfigured, r"site\.json"):
            carregar_registro(self.raiz)

    def test_aliases_locais_exigem_debug_e_slug(self):
        self.site("sol", ["sol.example"])
        self.assertNotIn("localhost", carregar_registro(self.raiz, debug=True).por_dominio)
        self.assertNotIn("localhost", carregar_registro(self.raiz, site_local="sol").por_dominio)
        dev = carregar_registro(self.raiz, debug=True, site_local="sol")
        for dominio in ("localhost", "127.0.0.1", "[::1]"):
            self.assertIs(dev.por_dominio[dominio], dev.por_slug["sol"])
        with self.assertRaisesRegex(ImproperlyConfigured, "DJANGO_DEV_SITE"):
            carregar_registro(self.raiz, debug=True, site_local="ausente")

    def test_get_head_isolamento_e_sem_fallback(self):
        self.site("sol", ["sol.example"])
        self.site("lua", ["lua.example"])
        registro = carregar_registro(self.raiz)
        templates = [{
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "OPTIONS": {"loaders": [("django.template.loaders.locmem.Loader", {
                "testes/inicio.html": 'Marca {{ site.perfil.rotulo }}{{ site.perfil|json_script:"dados" }}',
            })]},
        }]
        hosts = [*registro.por_dominio, "permitido-mas-sem-site.example"]
        with override_settings(VITRINES=registro, ALLOWED_HOSTS=hosts, TEMPLATES=templates):
            self.assertEqual(verificar_templates(None), [])
            um = self.client.get("/", HTTP_HOST="Sol.example.:443", HTTP_X_FORWARDED_HOST="lua.example")
            self.assertContains(um, "Marca sol")
            lua = self.client.get("/", HTTP_HOST="lua.example")
            self.assertContains(lua, "Marca lua")
            self.assertContains(lua, '"rotulo": "lua"')
            cabecalho = self.client.head("/", HTTP_HOST="sol.example")
            self.assertEqual(cabecalho.status_code, 200)
            self.assertEqual(cabecalho.content, b"")
            self.assertEqual(self.client.post("/", HTTP_HOST="lua.example").status_code, 405)
            self.assertEqual(self.client.get("/", HTTP_HOST="permitido-mas-sem-site.example").status_code, 404)
            self.assertEqual(self.client.get("/", HTTP_HOST="desconhecido.example").status_code, 400)
            self.assertEqual(self.client.get("/outro/", HTTP_HOST="sol.example").status_code, 404)

    def test_contrato_do_template_de_salao(self):
        def textos(campos):
            return {campo: f"Texto de {campo}" for campo in campos.split()}

        pasta = self.site("teste", ["teste.example"])
        (pasta / "static" / "teste").mkdir(parents=True)
        for nome in ("foto.webp", "logo.svg"):
            (pasta / "static" / "teste" / nome).touch()
        imagem = {"alt": "Corte em camadas", "caption": "Corte", "width": 300, "height": 400, "path": "teste/foto.webp"}
        opcao = {"value": "", "label": "Sem preferência"}
        dados = {
            "slug": "teste", "domains": ["teste.example"], "template": "saloes/inicio.html",
            "name": "Teste", "whatsapp": "5511987654321",
            "meta": textos("language title description robots theme_color"),
            "brand": {**textos("wordmark home_label"), "logo": "teste/logo.svg"},
            "navigation": textos("skip label services gallery cta"),
            "hero": {**textos("kicker title emphasis description cta services_link"), "image": imagem},
            "gallery": {**textos("kicker title emphasis description cta"), "image": dict(imagem)},
            "services_section": textos("kicker title"),
            "services": [textos("name title description cta")],
            "footer": textos("note"),
            "booking": {
                **textos("kicker close_label title description service_label period_label reference_label "
                         "optional_label preview_label copy_label share_label new_tab_label"),
                "periods": [opcao], "references": [opcao],
                "messages": textos("with_contact opening reference copied manual_copy"),
            },
        }
        arquivo = pasta / "site.json"
        arquivo.write_text(json.dumps(dados), encoding="utf-8")
        registro = carregar_registro(self.raiz)
        with override_settings(VITRINES=registro, ALLOWED_HOSTS=["teste.example"]):
            pagina = self.client.get("/", HTTP_HOST="teste.example")
            self.assertTemplateUsed(pagina, "saloes/fiodesol/inicio.html")
            self.assertContains(pagina, '"opening": "Texto de opening"')
        for caminho, invalido, erro in [
            (["hero", "title"], " ", "hero.title"),
            (["gallery", "image", "width"], False, "gallery.image.width"),
            (["brand", "logo"], "teste/inexistente.svg", "brand.logo"),
            (["brand", "stylesheet"], "outro/estilo.css", "brand.stylesheet"),
            (["services"], [], "services"),
            (["booking", "references"], [{"label": "referência"}], "value"),
            (["whatsapp"], "+55 11 123", "whatsapp"),
        ]:
            with self.subTest(caminho=caminho):
                alterado = deepcopy(dados)
                pai = alterado
                for parte in caminho[:-1]:
                    pai = pai[parte]
                pai[caminho[-1]] = invalido
                arquivo.write_text(json.dumps(alterado), encoding="utf-8")
                with self.assertRaisesRegex(ImproperlyConfigured, erro):
                    carregar_registro(self.raiz)

    def test_namespace_do_tema_compartilhado_reservado(self):
        self.site("saloes", ["certo.example"])
        with self.assertRaisesRegex(ImproperlyConfigured, "reservado"):
            carregar_registro(self.raiz)

    def test_coleta_preserva_urls_e_seleciona_apenas_midias_das_marcas_cadastradas(self):
        antiga = self.site("sol", ["sol.example"])
        pasta = self.raiz / "saloes" / "sol"
        pasta.parent.mkdir()
        antiga.rename(pasta)
        legado = pasta / "static" / "sol"
        legado.mkdir(parents=True)
        (legado / "tema.css").write_bytes(b"body{}")
        (legado / "foto.webp").write_bytes(b"foto da versao anterior")

        with tempfile.TemporaryDirectory() as temporario:
            midias = Path(temporario) / "midias"
            for relativo in ("sites/saloes/sol/foto.webp", "sites/saloes/sem-cadastro/foto.webp",
                             "prototipos/foto.webp", "privado/pedido.pdf"):
                arquivo = midias / relativo
                arquivo.parent.mkdir(parents=True)
                arquivo.write_bytes(relativo.encode())

            saida = Path(temporario) / "coleta"
            registro = carregar_registro(self.raiz, raiz_midias=midias / "sites")
            with override_settings(STATICFILES_DIRS=registro.diretorios_estaticos, STATIC_ROOT=saida):
                call_command("collectstatic", interactive=False, verbosity=0)
            self.assertEqual({p.relative_to(saida).as_posix() for p in saida.rglob("*") if p.is_file()},
                             {"sol/foto.webp", "sol/tema.css"})
            self.assertEqual((saida / "sol/foto.webp").read_bytes(), b"sites/saloes/sol/foto.webp")

    def test_slug_deve_ser_unico_entre_nichos(self):
        for nicho in ("saloes", "confeitarias"):
            marca = self.site("amora", [f"{nicho}.example"])
            grupo = self.raiz / nicho
            grupo.mkdir()
            marca.rename(grupo / marca.name)
        with self.assertRaisesRegex(ImproperlyConfigured, "já utilizado"):
            carregar_registro(self.raiz)


class ConfeitariaTests(SimpleTestCase):
    dominio = "mesa-de-amora.example"

    def test_selecao_por_dominio_com_arquivos_estaticos(self):
        confeitaria = self.client.get("/", HTTP_HOST=self.dominio)
        salao = self.client.get("/", HTTP_HOST="fiodesol.3esltech.com")
        self.assertTemplateUsed(salao, "saloes/fiodesol/inicio.html")
        self.assertTemplateUsed(confeitaria, "confeitarias/mesa-de-amora/inicio.html")
        for arquivo in ("saloes/fiodesol/inicio.css", "saloes/fiodesol/inicio.js"):
            self.assertContains(salao, f'"/static/{arquivo}"')
            self.assertNotContains(confeitaria, f'"/static/{arquivo}"')
            self.assertTrue(finders.find(arquivo), arquivo)
        css_confeitaria = "confeitarias/mesa-de-amora/inicio.css"
        self.assertContains(confeitaria, f'"/static/{css_confeitaria}"')
        self.assertNotContains(salao, f'"/static/{css_confeitaria}"')
        self.assertContains(confeitaria, "Mesa de Amora")
        self.assertNotContains(salao, "Mesa de Amora")
        self.assertNotContains(confeitaria, "Fio de Sol")
        site = settings.VITRINES.por_dominio[self.dominio]
        for arquivo in (site["photo"], site["recipes"], css_confeitaria, "fiodesol/sol.svg"):
            self.assertTrue(finders.find(arquivo), arquivo)

    def test_consulta_preenche_whatsapp_com_datas_e_opcoes_validas(self):
        dia = timezone.localdate() + timedelta(days=1)
        dados = {"produto": "Limão com iogurte", "tamanho": "Pequeno — 8 fatias", "data": dia.isoformat()}
        pagina = self.client.get("/", dados, HTTP_HOST=self.dominio)
        url = urlsplit(pagina.context["link_whatsapp"])
        self.assertEqual((url.scheme, url.netloc, url.path), ("https", "wa.me", "/"))
        mensagem, = parse_qs(url.query)["text"]
        for trecho in (dados["produto"], dados["tamanho"], dia.strftime("%d/%m/%Y")):
            self.assertIn(trecho, mensagem)
        for mudanca in ({"produto": "inexistente"}, {"tamanho": "especial"}, {"data": "2000-01-01"}):
            erro = self.client.get("/", dados | mudanca, HTTP_HOST=self.dominio)
            self.assertTrue(erro.context["pedido"].errors)
            self.assertNotContains(erro, "https://wa.me/")
