# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

# Module imports
from plane.db.models import WorkspaceAuthenticationSAML

from .base import BaseSerializer


class WorkspaceAuthenticationSAMLSerializer(BaseSerializer):
    class Meta:
        model = WorkspaceAuthenticationSAML
        fields = [
            "id",
            "workspace",
            "is_enabled",
            "idp_entity_id",
            "idp_sso_url",
            "idp_slo_url",
            "idp_x509_certificate",
            "email_attribute",
            "first_name_attribute",
            "last_name_attribute",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "workspace", "created_at", "updated_at"]
