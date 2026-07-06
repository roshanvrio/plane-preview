# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

# Django imports
from django.db import models

# Module imports
from .base import BaseModel


class WorkspaceAuthenticationSAML(BaseModel):
    """Per-workspace SAML 2.0 SSO configuration (SP-initiated, IdP details supplied by the workspace admin)."""

    workspace = models.OneToOneField(
        "db.Workspace", on_delete=models.CASCADE, related_name="saml_configuration"
    )
    is_enabled = models.BooleanField(default=False)
    # Identity Provider details
    idp_entity_id = models.CharField(max_length=1000, blank=True)
    idp_sso_url = models.URLField(max_length=1000, blank=True)
    idp_slo_url = models.URLField(max_length=1000, blank=True)
    idp_x509_certificate = models.TextField(blank=True)
    # Attribute mapping - names of the SAML assertion attributes that carry user profile data
    email_attribute = models.CharField(max_length=255, blank=True, default="email")
    first_name_attribute = models.CharField(max_length=255, blank=True, default="firstName")
    last_name_attribute = models.CharField(max_length=255, blank=True, default="lastName")

    class Meta:
        verbose_name = "Workspace Authentication SAML"
        verbose_name_plural = "Workspace Authentication SAMLs"
        db_table = "workspace_authentication_samls"
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.workspace.slug} <SAML: {self.is_enabled}>"

    def is_configured(self):
        return bool(self.idp_entity_id and self.idp_sso_url and self.idp_x509_certificate)
