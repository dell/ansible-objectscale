# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# -*- coding: utf-8 -*-
# Copyright (c) 2026 Dell Inc., or its subsidiaries. All rights reserved.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Checks that the security_config and security_config_info documentation matches the code."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import yaml

from ansible_collections.dellemc.objectscale.plugins.doc_fragments.objectscale import ModuleDocFragment
from ansible_collections.dellemc.objectscale.plugins.module_utils import utils
from ansible_collections.dellemc.objectscale.plugins.module_utils.security_config_api import CATEGORY_MAP, FIELD_MAP, FIELD_TYPES
from ansible_collections.dellemc.objectscale.plugins.modules import security_config as sc
from ansible_collections.dellemc.objectscale.plugins.modules import security_config_info as info

COLLECTION_ROOT = Path(__file__).resolve().parents[4]
NEW_MODULES = ('security_config', 'security_config_info')
FRAGMENT = 'dellemc.objectscale.objectscale'
TYPE_NAMES = {bool: 'bool', int: 'int', str: 'str'}


def load(module):
    return {name: yaml.safe_load(getattr(module, name)) for name in ('DOCUMENTATION', 'EXAMPLES', 'RETURN')}


@pytest.fixture(scope='module')
def config_docs():
    return load(sc)


@pytest.fixture(scope='module')
def info_docs():
    return load(info)


def notes_text(docs):
    return ' '.join(str(n) for n in docs['DOCUMENTATION']['notes'])


def captured_argument_spec(module):
    captured = {}

    def fake_module(argument_spec, **kwargs):
        captured['spec'] = argument_spec
        fake = MagicMock()
        fake.params = {'objectscale_host': 'h', 'objectscale_port': 4443, 'timeout': 30}
        fake.fail_json.side_effect = SystemExit
        fake.exit_json.side_effect = SystemExit
        return fake

    with patch.object(module, 'AnsibleModule', side_effect=fake_module), \
            patch.object(module.utils, 'get_objectscale_connection'), \
            patch.object(module, 'SecurityConfigApi'), \
            patch('socket.setdefaulttimeout'):
        with pytest.raises(SystemExit):
            module.main()
    return captured['spec']


class TestSecurityConfigDocs:

    def test_documented_options_are_exactly_the_18_settings(self, config_docs):
        assert set(config_docs['DOCUMENTATION']['options']) == set(FIELD_MAP)

    def test_documented_types_match_the_argument_spec(self, config_docs):
        spec = captured_argument_spec(sc)
        for name, option in config_docs['DOCUMENTATION']['options'].items():
            assert option['type'] == spec[name]['type'] == TYPE_NAMES[FIELD_TYPES[name]], name

    def test_every_option_names_its_api_field(self, config_docs):
        for name, api_name in FIELD_MAP.items():
            description = ' '.join(config_docs['DOCUMENTATION']['options'][name]['description'])
            assert f'API field C({api_name})' in description, name

    def test_every_option_has_a_description(self, config_docs):
        for name, option in config_docs['DOCUMENTATION']['options'].items():
            assert option['description'] and all(isinstance(line, str) and line for line in option['description']), name

    def test_user_inactive_lock_days_follows_the_admin_guide_wording(self, config_docs):
        text = ' '.join(config_docs['DOCUMENTATION']['options']['user_inactive_lock_days']['description'])
        assert 'Max lock day' in text and 'password has not been changed' in text
        assert 'inactivity' not in text

    def test_range_limits_are_documented(self, config_docs):
        options = config_docs['DOCUMENTATION']['options']
        for name, (low, high) in sc.RANGE_LIMITS.items():
            text = ' '.join(options[name]['description'])
            assert str(low) in text, f'{name}: minimum {low} not documented'
            if high is not None:
                assert str(high) in text, f'{name}: maximum {high} not documented'
        assert str(sc.USER_AGREEMENT_MAX_LENGTH) in ' '.join(options['user_agreement_text']['description'])

    def test_admin_guide_tables_are_referenced(self, config_docs):
        options = config_docs['DOCUMENTATION']['options']
        for name, category in CATEGORY_MAP.items():
            text = ' '.join(options[name]['description'])
            if name in ('password_max_total_char_count', 'session_max_life_time_minutes'):
                assert 'API only' in text, name
            else:
                table = {'password_policy': 'Table 95', 'account_lockout': 'Table 95',
                         'session_management': 'Table 96', 'user_agreement': 'Table 97'}[category]
                assert table in text, name

    def test_uses_the_shared_connection_fragment_and_declares_attributes(self, config_docs):
        doc = config_docs['DOCUMENTATION']
        assert doc['extends_documentation_fragment'] == [FRAGMENT]
        assert doc['attributes']['check_mode']['support'] == 'full'
        assert doc['attributes']['diff_mode']['support'] == 'full'

    def test_seealso_points_to_the_info_module(self, config_docs):
        assert {'module': 'dellemc.objectscale.security_config_info',
                'description': 'Read the same security settings.'} in config_docs['DOCUMENTATION']['seealso']

    def test_notes_cover_roles_api_only_fields_concurrency_and_troubleshooting(self, config_docs):
        text = notes_text(config_docs)
        for expected in ('System Administrator', 'Security Administrator', 'Table 95', 'Table 96', 'Table 97',
                         'API-only', 'last-write-wins', 'Troubleshooting', 'Failed to connect to ObjectScale',
                         'Validation error', 'cross-field', 'Administration Guide', 'I(timeout)', 'four times',
                         'System Monitor', 'Insufficient permissions', '4.3 and 4.4', 'portal ui check on 4.4',
                         'Authentication failed for user', 'Namespace Administrator'):
            assert expected.lower() in text.lower(), expected

    def test_examples_only_use_documented_options(self, config_docs):
        allowed = set(config_docs['DOCUMENTATION']['options']) | set(utils.get_objectscale_management_host_parameters())
        assert len(config_docs['EXAMPLES']) >= 6
        for task in config_docs['EXAMPLES']:
            arguments = task['dellemc.objectscale.security_config']
            assert set(arguments) <= allowed, set(arguments) - allowed
            assert any(k in FIELD_MAP for k in arguments), task['name']

    def test_examples_use_valid_values(self, config_docs):
        for task in config_docs['EXAMPLES']:
            settings = {k: v for k, v in task['dellemc.objectscale.security_config'].items() if k in FIELD_MAP}
            assert sc.validate_ranges(settings) is None, task['name']

    def test_return_documents_the_four_categories(self, config_docs):
        ret = config_docs['RETURN']
        assert set(ret) == {'changed', 'security_config', 'timing'}
        assert set(ret['security_config']['contains']) == set(CATEGORY_MAP.values())

    def test_return_documents_the_timing_keys(self, config_docs):
        timing = config_docs['RETURN']['timing']
        assert timing['type'] == 'dict'
        assert set(timing['contains']) == {'login_seconds', 'get_seconds', 'put_seconds', 'readback_get_seconds', 'module_seconds'}
        assert all(entry['type'] == 'float' for entry in timing['contains'].values())

    def test_return_lists_every_field_of_every_category(self, config_docs):
        contains = config_docs['RETURN']['security_config']['contains']
        assert set(contains) == set(CATEGORY_MAP.values())
        for name, category in CATEGORY_MAP.items():
            assert f'C({name})' in ' '.join(contains[category]['description']), name


class TestSecurityConfigInfoDocs:

    def test_takes_only_the_connection_options(self, info_docs):
        doc = info_docs['DOCUMENTATION']
        assert 'options' not in doc
        assert doc['extends_documentation_fragment'] == [FRAGMENT]
        assert set(captured_argument_spec(info)) == set(utils.get_objectscale_management_host_parameters())

    def test_attributes_declare_check_mode_and_no_diff(self, info_docs):
        attributes = info_docs['DOCUMENTATION']['attributes']
        assert attributes['check_mode']['support'] == 'full'
        assert attributes['diff_mode']['support'] == 'none'

    def test_seealso_points_to_the_update_module(self, info_docs):
        assert info_docs['DOCUMENTATION']['seealso'][0]['module'] == 'dellemc.objectscale.security_config'

    def test_notes_cover_roles_api_only_fields_and_troubleshooting(self, info_docs):
        text = notes_text(info_docs).lower()
        for expected in ('system monitor', 'insufficient permissions', 'unrestricted', '4.3 and 4.4',
                         'portal ui check on 4.4', 'authentication failed for user', 'namespace administrator',
                         'system administrator', 'security administrator',
                         'api only', 'troubleshooting', 'failed to connect to objectscale', 'table',
                         'i(timeout)', 'four times'):
            assert expected in text, expected

    def test_return_lists_every_field_of_every_category(self, info_docs):
        contains = info_docs['RETURN']['security_config']['contains']
        assert set(contains) == set(CATEGORY_MAP.values())
        for name, category in CATEGORY_MAP.items():
            assert f'C({name})' in ' '.join(contains[category]['description']), name

    def test_return_documents_the_timing_keys(self, info_docs):
        timing = info_docs['RETURN']['timing']
        assert timing['type'] == 'dict'
        assert set(timing['contains']) == {'login_seconds', 'get_seconds', 'module_seconds'}

    def test_example_uses_the_module_and_the_returned_structure(self, info_docs):
        tasks = info_docs['EXAMPLES']
        assert 'dellemc.objectscale.security_config_info' in tasks[0]
        assert 'security_config.session_management' in str(tasks[1])


class TestSharedFragment:

    def test_fragment_defines_the_connection_options_the_modules_accept(self):
        fragment = yaml.safe_load(ModuleDocFragment.DOCUMENTATION)['options']
        spec = utils.get_objectscale_management_host_parameters()
        assert set(fragment) == set(spec)
        for name, option in fragment.items():
            assert option['type'] == spec[name]['type'], name
            assert option.get('default') == spec[name].get('default'), name


@pytest.fixture(scope='module')
def changelog():
    return yaml.safe_load((COLLECTION_ROOT / 'changelogs' / 'changelog.yaml').read_text())


class TestReleaseMetadata:
    """The changelog, version_added, README and generated docs pages describe the same two new modules."""

    def release_with(self, changelog, module):
        releases = [v for v, r in changelog['releases'].items()
                    if module in [m['name'] for m in r.get('changes', {}).get('modules', r.get('modules', []))]]
        assert len(releases) == 1, f'{module} must be announced in exactly one release, found {releases}'
        return releases[0]

    def test_both_modules_are_announced_in_one_release_with_descriptions(self, changelog):
        """security_config/security_config_info ship together in the same 1.1.0 release as
        notification_target/notification_target_info (two independently-developed feature sets
        released together); the release entry must still describe both of this module's own
        entries with a description and the collection-root namespace."""
        versions = {self.release_with(changelog, m) for m in NEW_MODULES}
        assert len(versions) == 1
        release = changelog['releases'][versions.pop()]
        entries = {m['name']: m for m in release['modules']}
        assert set(NEW_MODULES) <= set(entries)
        assert all(m['description'] and m['namespace'] == '' for m in
                   (entries[name] for name in NEW_MODULES))
        assert release['changes']['minor_changes']

    @pytest.mark.parametrize('module', [sc, info], ids=NEW_MODULES)
    def test_version_added_matches_the_changelog_release(self, changelog, module):
        doc = yaml.safe_load(module.DOCUMENTATION)
        assert doc['version_added'] == self.release_with(changelog, doc['module'])

    @pytest.mark.parametrize('module', NEW_MODULES)
    def test_readme_lists_the_module_and_its_docs_page_exists(self, module):
        readme = (COLLECTION_ROOT / 'README.md').read_text()
        link = f'docs/modules/{module}.rst)'
        assert link in readme
        assert (COLLECTION_ROOT / 'docs' / 'modules' / f'{module}.rst').is_file()
        line = next(line for line in readme.splitlines() if link in line)
        assert ' - ' in line and len(line.split(' - ', 1)[1]) > 20, 'README entry needs a description'

    @pytest.mark.parametrize('module', NEW_MODULES)
    def test_docs_page_matches_the_module(self, module):
        page = (COLLECTION_ROOT / 'docs' / 'modules' / f'{module}.rst').read_text()
        doc = yaml.safe_load(getattr(sc if module == 'security_config' else info, 'DOCUMENTATION'))
        assert f'dellemc.objectscale.{module} module' in page
        assert doc['short_description'] in page
        assert f"New in dellemc.objectscale {doc['version_added']}" in page

    def test_changelog_markdown_mentions_both_modules(self):
        text = (COLLECTION_ROOT / 'CHANGELOG.rst').read_text()
        top = text.split('## [1.0.0]')[0]
        assert all(f'`dellemc.objectscale.{m}`' in top for m in NEW_MODULES)
