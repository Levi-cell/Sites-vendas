from django.apps import AppConfig
from django.conf import settings
from django.core import checks
from django.template import TemplateDoesNotExist, TemplateSyntaxError
from django.template.loader import get_template


@checks.register(checks.Tags.templates)
def verificar_templates(app_configs, **kwargs):
    erros = []
    for slug, site in settings.VITRINES.por_slug.items():
        try:
            get_template(site["template"])
        except (TemplateDoesNotExist, TemplateSyntaxError) as erro:
            erros.append(checks.Error(
                f"Template de {slug!r} ausente ou inválido: {site['template']} ({erro})",
                id="vitrines.E001",
            ))
    return erros


class VitrinesConfig(AppConfig):
    name = "sites.vitrines"
