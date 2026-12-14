# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright (c) 2025 Dell Inc., or its subsidiaries. All Rights Reserved.

# Licensed under the Mozilla Public License Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at

#     http://mozilla.org/MPL/2.0/


# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

def _normalizeObjectScaleLink(json_obj: dict) -> dict:
    """
    Look recursively through all schemas.
    Any property that looks like a link, should be normalised to Link.
    """
    common_type = {
        "type": "object",
        "properties": {
            "rel": {
                "type": "string",
                "description": "Relationship type of the hyperlink"
            },
            "href": {
                "type": "string",
                "description": "Hyperlink URL to the related resource"
            }
        },
        "description": "Hyperlink to the details for this resource"
    }
    common_ref = {
        "$ref": "#/components/schemas/Link"
    }

    def _rec_helper(obj: any) -> bool:
        if obj == common_type:
            return True
        elif isinstance(obj, dict):
            for key, item in obj.items():
                if _rec_helper(item):
                    obj[key] = common_ref
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                if _rec_helper(item):
                    obj[i] = common_ref
        return False
    _rec_helper(json_obj['components']['schemas'])
    json_obj['components']['schemas']['Link'] = common_type
    return json_obj


_AUTH_PROVIDER_PLURAL_NAMES = {
    "server_url": "server_urls",
    "domain": "domains",
    "group_whitelist_value": "group_whitelist_values",
    "group_object_class": "group_object_classes",
    "group_member_attribute": "group_member_attributes",
    "tag": "tags",
}


def _normalizeAuthProviderModels(json_obj: dict) -> dict:
    """
    Align AuthProviderService schemas with the JSON the API actually sends and accepts.
    The published schemas use the singular XML element names for array properties and
    describe the *_changes objects as a single array, while the API examples (and the
    wire format) use plural names and {"add": [...], "remove": [...]} change objects.
    """
    string_array = {"type": "array", "items": {"type": "string"}}
    for name, schema in json_obj['components']['schemas'].items():
        if not name.startswith("AuthProviderService_") or 'properties' not in schema:
            continue
        props = {}
        for prop_name, prop in schema['properties'].items():
            if prop_name.endswith("_changes"):
                prop = {
                    "type": "object",
                    "properties": {
                        "add": dict(string_array, description="Values to add."),
                        "remove": dict(string_array, description="Values to remove."),
                    },
                    "description": prop.get("description", "Values to add and remove."),
                }
            props[_AUTH_PROVIDER_PLURAL_NAMES.get(prop_name, prop_name)] = prop
        schema['properties'] = props
    return json_obj


def NormalizeObjectScaleModels(json_obj: dict) -> dict:
    """
    Normalize ObjectScale specific models.
    """
    ret = _normalizeObjectScaleLink(json_obj)
    ret = _normalizeAuthProviderModels(ret)
    return ret
