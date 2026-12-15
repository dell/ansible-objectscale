# -*- coding: utf-8 -*-
# Copyright (c) 2026 Dell Inc., or its subsidiaries. All rights reserved.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type


class ModuleExit(SystemExit):
    """Raised by a mocked exit_json/fail_json, mirroring AnsibleModule which never returns."""


def exits(module):
    """Make exit_json/fail_json on a mocked module stop execution like the real AnsibleModule."""
    module.exit_json.side_effect = ModuleExit
    module.fail_json.side_effect = ModuleExit
    return module
