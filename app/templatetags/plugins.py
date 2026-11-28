from django import template
from app.plugins import get_active_plugins
import itertools
import json

register = template.Library()

@register.simple_tag(takes_context=False)
def get_plugins_js_includes():
    plugins = get_active_plugins()
    versions = json.dumps({p.get_name(): p.get_version() for p in plugins})
    # Flatten all urls for all plugins
    js_urls = list(itertools.chain(*[plugin.get_include_js_urls() for plugin in plugins]))
    return "\n".join(["<script>window.PluginVersions = {};</script>".format(versions)] + list(map(lambda url: "<script src='{}'></script>".format(url), js_urls)))

@register.simple_tag(takes_context=False)
def get_plugins_css_includes():
    # Flatten all urls for all plugins
    css_urls = list(itertools.chain(*[plugin.get_include_css_urls() for plugin in get_active_plugins()]))
    return "\n".join(map(lambda url: "<link href='{}' rel='stylesheet' type='text/css'>".format(url), css_urls))

@register.simple_tag()
def get_plugins_main_menus():
    # Flatten list of menus
    return list(itertools.chain(*[plugin.main_menu() for plugin in get_active_plugins()]))

@register.simple_tag(takes_context=True)
def get_plugins_admin_menus(context):
    # Administration pages of active plugins that the current user can see
    user = context['request'].user
    menus = [plugin.admin_menu() for plugin in get_active_plugins()]
    return [m for m in menus if m is not None and (not m.admin_only or user.is_superuser)]
