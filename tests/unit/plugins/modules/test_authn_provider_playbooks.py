# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# -*- coding: utf-8 -*-
# Copyright (c) 2026 Dell Inc., or its subsidiaries. All rights reserved.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Guard the authn_provider / authn_provider_info example playbooks (AC-026, AC-029)."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import os
import re
import shutil
import subprocess

import pytest
import yaml

from ansible_collections.dellemc.objectscale.plugins.modules import authn_provider, authn_provider_info

COLLECTION_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
PLAYBOOKS = {
    'authn_provider': os.path.join(COLLECTION_ROOT, 'playbooks', 'modules', 'authn_provider.yml'),
    'authn_provider_info': os.path.join(COLLECTION_ROOT, 'playbooks', 'modules', 'authn_provider_info.yml'),
}
CONNECTION = {'objectscale_host', 'objectscale_port', 'objectscale_username', 'objectscale_password',
              'validate_certs', 'timeout'}


def load(name):
    with open(PLAYBOOKS[name]) as f:
        return yaml.safe_load(f)


def module_tasks(tasks, name):
    """Yield the module arguments of every task (including block/rescue/always) using the module."""
    for task in tasks:
        for key in ('block', 'rescue', 'always'):
            if key in task:
                yield from module_tasks(task[key], name)
        key = 'dellemc.objectscale.%s' % name
        if key in task:
            yield dict(task[key] or {}, _task=task)


def flatten(tasks):
    """Return every task, including those nested in block/rescue/always."""
    out = []
    for task in tasks:
        out.append(task)
        for key in ('block', 'rescue', 'always'):
            out.extend(flatten(task.get(key, [])))
    return out


def all_tasks(name):
    plays = load(name)
    return flatten([t for play in plays for t in play['tasks']])


@pytest.mark.parametrize('name', sorted(PLAYBOOKS))
def test_playbook_exists_and_uses_only_documented_options(name):
    module = authn_provider if name == 'authn_provider' else authn_provider_info
    documented = set(yaml.safe_load(module.DOCUMENTATION)['options']) | CONNECTION
    uses = list(module_tasks(all_tasks(name), name))
    assert uses
    for args in uses:
        used = set(args) - {'_task'}
        assert used <= documented, used - documented


def test_authn_provider_playbook_demonstrates_every_parameter():
    params = set(authn_provider.AuthnProvider.get_authn_provider_parameters())
    used = set()
    for args in module_tasks(all_tasks('authn_provider'), 'authn_provider'):
        used |= set(args)
    assert params <= used, params - used


def test_authn_provider_playbook_covers_use_cases():
    uses = list(module_tasks(all_tasks('authn_provider'), 'authn_provider'))
    assert any(a.get('mode') == 'ldap' for a in uses)
    assert any(a.get('mode') == 'ad' and a.get('group_whitelist_values') for a in uses)
    assert any(a.get('state') == 'absent' for a in uses)
    assert any(a['_task'].get('check_mode') and a['_task'].get('diff') for a in uses)
    assert any(t.get('rescue') for t in all_tasks('authn_provider')), 'error handling with block/rescue'


def test_authn_provider_info_playbook_covers_queries():
    uses = list(module_tasks(all_tasks('authn_provider_info'), 'authn_provider_info'))
    assert any('name' in a for a in uses)
    assert any('id' in a for a in uses)
    assert any('name' not in a and 'id' not in a for a in uses)


@pytest.mark.parametrize('name', sorted(PLAYBOOKS))
def test_no_literal_endpoints_or_secrets(name):
    with open(PLAYBOOKS[name]) as f:
        text = f.read()
    assert not re.search(r'\b\d{1,3}(\.\d{1,3}){3}\b', text), 'literal IP address'
    for args in module_tasks(all_tasks(name), name):
        for key in ('objectscale_host', 'objectscale_username', 'objectscale_password', 'manager_password'):
            if key in args:
                assert '{{' in str(args[key]), key


@pytest.mark.parametrize('name', sorted(PLAYBOOKS))
def test_provider_names_use_example_prefix(name):
    for args in module_tasks(all_tasks(name), name):
        if 'name' in args and '{{' not in str(args['name']):
            assert str(args['name']).startswith('authn-example-'), args['name']


def ansible_playbook_starts(env):
    """True when ansible-playbook can run here (it cannot under the older Pythons ansible-test also uses)."""
    return subprocess.run(['ansible-playbook', '--version'], capture_output=True, text=True, env=env,
                          check=False).returncode == 0


@pytest.mark.skipif(shutil.which('ansible-playbook') is None, reason='ansible-playbook not available')
@pytest.mark.parametrize('name', sorted(PLAYBOOKS))
def test_syntax_check(name):
    collections_path = os.path.dirname(os.path.dirname(os.path.dirname(COLLECTION_ROOT)))
    env = dict(os.environ, ANSIBLE_COLLECTIONS_PATH=collections_path)
    if not ansible_playbook_starts(env):
        pytest.skip('ansible-playbook does not start in this Python environment')
    result = subprocess.run(['ansible-playbook', '--syntax-check', PLAYBOOKS[name]],
                            capture_output=True, text=True, env=env, check=False)
    assert result.returncode == 0, result.stdout + result.stderr


def test_cleanup_always_runs():
    plays = load('authn_provider')
    lifecycle = [t for t in plays[0]['tasks'] if 'always' in t]
    assert lifecycle, 'lifecycle block with an always section'
    cleanup = list(module_tasks(lifecycle[0]['always'], 'authn_provider'))
    assert any(a.get('state') == 'absent' and a['_task'].get('loop') for a in cleanup)


def test_rescue_example_fails_if_change_is_accepted():
    guarded = [t for t in all_tasks('authn_provider') if t.get('rescue')]
    assert guarded and any('ansible.builtin.fail' in t for t in guarded[0]['block'])


def test_key_parameters_are_commented():
    with open(PLAYBOOKS['authn_provider']) as f:
        comments = ' '.join(line.strip() for line in f if line.strip().startswith('#'))
    for topic in ('%U', 'group_attribute', 'ldaps://', 'connectivity', 'whitelist',
                  'group_object_classes', 'group_member_attributes'):
        assert topic in comments, topic


@pytest.mark.parametrize('name', sorted(PLAYBOOKS))
def test_no_double_blank_lines(name):
    with open(PLAYBOOKS[name]) as f:
        assert '\n\n\n' not in f.read()
