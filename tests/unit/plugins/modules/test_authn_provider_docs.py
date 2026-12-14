# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# -*- coding: utf-8 -*-
# Copyright (c) 2026 Dell Inc., or its subsidiaries. All rights reserved.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Keep the authn_provider / authn_provider_info documentation in step with the code (AC-024, AC-025)."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import yaml
import pytest

from ansible_collections.dellemc.objectscale.plugins.modules import authn_provider, authn_provider_info

MODULES = {
    'authn_provider': (authn_provider, authn_provider.AuthnProvider.get_authn_provider_parameters),
    'authn_provider_info': (authn_provider_info, authn_provider_info.AuthnProviderInfo.get_authn_provider_info_parameters),
}


def docs(module):
    return yaml.safe_load(module.DOCUMENTATION)


@pytest.mark.parametrize('name', sorted(MODULES))
def test_every_parameter_documented_with_matching_type_and_choices(name):
    module, spec_fn = MODULES[name]
    options = docs(module)['options']
    for param, spec in spec_fn().items():
        assert param in options, param
        assert options[param]['type'] == spec['type'], param
        assert options[param].get('choices') == spec.get('choices'), param
        assert options[param].get('default') == spec.get('default'), param
        assert options[param].get('required', False) == spec.get('required', False), param
        if spec['type'] == 'list':
            assert options[param]['elements'] == spec['elements'], param
    assert set(options) == set(spec_fn()), 'documented options without a parameter'


@pytest.mark.parametrize('name', sorted(MODULES))
def test_shared_fragment_and_attributes(name):
    module = MODULES[name][0]
    doc = docs(module)
    assert doc['extends_documentation_fragment'] == ['dellemc.objectscale.objectscale']
    assert set(doc['attributes']) == {'check_mode', 'diff_mode'}


def test_attribute_support_levels():
    assert docs(authn_provider)['attributes']['check_mode']['support'] == 'partial'
    assert docs(authn_provider)['attributes']['diff_mode']['support'] == 'partial'
    assert docs(authn_provider_info)['attributes']['check_mode']['support'] == 'full'
    assert docs(authn_provider_info)['attributes']['diff_mode']['support'] == 'N/A'


def test_manager_password_documented_as_not_logged_and_never_returned():
    description = ' '.join(docs(authn_provider)['options']['manager_password']['description'])
    assert 'not logged' in description.lower()
    for module in (authn_provider, authn_provider_info):
        assert 'manager_password' in module.RETURN and 'never returned' in module.RETURN


def test_troubleshooting_notes():
    notes = ' '.join(docs(authn_provider)['notes'])
    for topic in ('Connection to LDAP server', 'bind', 'group_attribute cannot be changed',
                  'Operation requires SECURITY_ADMIN role', 'manager_password is required'):
        assert topic in notes, topic


def test_examples_cover_ldap_and_ad_use_cases():
    examples = yaml.safe_load(authn_provider.EXAMPLES)
    tasks = [t['dellemc.objectscale.authn_provider'] for t in examples]
    assert any(t.get('mode') == 'ldap' and t.get('state', 'present') == 'present' for t in tasks)
    ad = [t for t in tasks if t.get('mode') == 'ad']
    assert ad and ad[0].get('group_whitelist_values') and ad[0].get('group_object_classes')
    assert any('manager_password' in t and 'mode' not in t for t in tasks), 'update of an enabled provider'
    assert any(t.get('state') == 'absent' for t in tasks)
    assert any(set(t) & {'group_whitelist_values', 'domains'} and 'mode' not in t for t in tasks), 'list convergence'
    names = [t['name'] for t in examples]
    assert any('check mode' in n.lower() for n in names)


def test_info_examples():
    tasks = [t['dellemc.objectscale.authn_provider_info'] for t in yaml.safe_load(authn_provider_info.EXAMPLES)]
    assert any('name' in t for t in tasks) and any('id' in t for t in tasks)
    assert any('name' not in t and 'id' not in t for t in tasks)


@pytest.mark.parametrize('name', sorted(MODULES))
def test_examples_use_only_documented_options(name):
    module = MODULES[name][0]
    documented = set(docs(module)['options']) | {
        'objectscale_host', 'objectscale_port', 'objectscale_username', 'objectscale_password',
        'validate_certs', 'timeout'}
    for task in yaml.safe_load(module.EXAMPLES):
        args = task['dellemc.objectscale.%s' % name]
        assert set(args) <= documented, set(args) - documented


# ---- Collection standards (part6, AC-027/AC-029) ----
import os

COLLECTION_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))


@pytest.mark.parametrize('name', sorted(MODULES))
def test_version_added_is_next_minor_release(name):
    assert str(docs(MODULES[name][0])['version_added']) == '1.1.0'


@pytest.mark.parametrize('name', sorted(MODULES))
def test_rst_doc_exists_and_matches_module(name):
    path = os.path.join(COLLECTION_ROOT, 'docs', 'modules', '%s.rst' % name)
    with open(path) as f:
        rst = f.read()
    doc = docs(MODULES[name][0])
    lines = rst.splitlines()
    while lines and (not lines[0].strip() or (lines[0].startswith('.. ') and not lines[0].startswith('.. _'))):
        lines.pop(0)  # leading RST comments, such as the copyright header
    assert '\n'.join(lines).startswith('.. _%s_module:' % name)
    assert doc['short_description'].replace('-', '\\-') in rst
    for option in doc['options']:
        assert '\n  %s (' % option in rst, option


@pytest.mark.parametrize('name', sorted(MODULES))
def test_readme_lists_module(name):
    with open(os.path.join(COLLECTION_ROOT, 'README.md')) as f:
        readme = f.read()
    assert '(https://github.com/dell/ansible-objectscale/blob/main/docs/modules/%s.rst)' % name in readme


def test_no_changelog_fragment_without_config():
    # The collection has no changelogs/config.yaml, so ansible-test's changelog sanity test fails
    # on any fragment; by decision no fragment is added for these modules.
    assert not os.path.exists(os.path.join(COLLECTION_ROOT, 'changelogs', 'fragments', 'authn_provider.yml'))
