**Ansible Modules for Dell Technologies ObjectScale**
=========================================
### Release Notes 1.1.0

>   © 2026 Dell Inc. or its subsidiaries. All rights reserved. Dell,
>   and other trademarks are trademarks of Dell Inc. or its
>   subsidiaries. Other trademarks may be trademarks of their respective
>   owners.

Content
-------
These release notes contain supplemental information about Ansible
Modules for Dell Technologies (Dell) ObjectScale.

-   [Revision History](#revision-history)
-   [Product Description](#product-description)
-   [New Features & Enhancements](#new-features--enhancements)
-   [Known Issues](#known-issues)
-   [Limitations](#limitations)
-   [Distribution](#distribution)
-   [Documentation](#documentation)

Revision history
----------------
The table in this section lists the revision history of this document.

Table 1. Revision history

|| Revision | Date         | Description                                               |
||----------|--------------|-----------------------------------------------------------|
|| 01       | June 2026 | Ansible Modules for Dell ObjectScale 1.0.0 |
|| 02       | December 2026 | Ansible Modules for Dell ObjectScale 1.1.0 |

Product Description
-------------------
The Ansible modules for Dell ObjectScale are used to automate and orchestrate the deployment, configuration, and management of Dell ObjectScale object storage systems. The capabilities of Ansible modules are managing Buckets, IAM users, IAM groups, IAM roles, IAM policies, IAM inline policies, IAM identity providers, IAM user access keys, IAM policy attachments, Namespaces, Replication groups, Storage pools, VDC information, VDC certificates, VDC certificate chains, Management users, Object users, webhook notification targets, security settings, LDAP and Active Directory authentication providers, and obtaining high-level information about an ObjectScale system. The options available are list, show, create, delete, and modify.

New features & enhancements
---------------------------
This section describes the features or enhancements of the Ansible Modules for Dell ObjectScale for this release.

The Ansible Modules for Dell ObjectScale release 1.1.0 provides the following features:

- Added support for ObjectScale 4.4. All 39 modules were qualified on ObjectScale 4.4 (4.4.0.0.143516); 538 of 538 qualification test cases pass. ObjectScale 4.3 stays supported from the 1.0.0 qualification
- `authn_provider` and `authn_provider_info` modules for LDAP and Active Directory authentication providers
- `notification_target` and `notification_target_info` modules for webhook notification targets
- `security_config` and `security_config_info` modules for password rules, account lockout, session management and the user agreement banner
- `iam_user`: inline policies are no longer rejected with `MalformedPolicyDocument`
- `iam_role_info`: listing all roles (no `role_name`) no longer fails

The Ansible Modules for Dell ObjectScale release 1.0.0 provided the following features:

- Bucket Management modules for object storage operations
- Identity & Access Management modules for IAM operations (users, groups, roles, policies, inline policies, identity providers, access keys, policy attachments)
- Namespace Management modules for namespace operations
- Replication modules for replication group management
- Storage Pool Management modules for storage pool operations
- VDC Management modules (VDC info, certificates, certificate chains)
- Management User and Object User modules
- Comprehensive info modules for gathering system information
- Standardized structure following Dell Ansible collection patterns
- Idempotency support for all operations

Known issues
------------
- `replication_group`: on ObjectScale 4.4, updating only the `description` of an existing replication group fails with `Replication Group exists` (the cluster returns HTTP 400).
- `replication_group`: ObjectScale 4.1 to 4.4 have no working replication group delete API, so `state: absent` fails with "not supported". A rename creates the new group and then fails to delete the old one.

Limitations
-----------
- `namespace` does not support check mode or diff mode; `bucket` and `storage_pool` do not support diff mode.
- `iam_user` compares inline policy documents exactly as ObjectScale returns them. ObjectScale returns `Action` as a list, so give it as a list to keep repeated runs idempotent.
- The connected ObjectScale version is not detected; an operation that a release does not support fails with the error returned by ObjectScale.

Distribution
------------
The software package is available for download from the [Ansible Modules
for ObjectScale GitHub](https://github.com/dell/ansible-objectscale/tree/main) page.

Documentation
-------------
The documentation is available on [Ansible Modules for ObjectScale GitHub](https://github.com/dell/ansible-objectscale/tree/main/docs)
page. It includes these:
- README
- Release Notes (this document)
