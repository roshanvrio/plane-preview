# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

# Django imports
from django.conf import settings as django_settings

from plane.authentication.adapter.error import (
    AUTHENTICATION_ERROR_CODES,
    AuthenticationException,
)

# Module imports
from plane.authentication.adapter.saml import SamlAdapter
from plane.db.models import Workspace, WorkspaceAuthenticationSAML

REDIRECT_BINDING = "urn:oasis:names:tc:SAML:2.0:bindings:HTTP-Redirect"
POST_BINDING = "urn:oasis:names:tc:SAML:2.0:bindings:HTTP-POST"


class WorkspaceSAMLProvider(SamlAdapter):
    provider = "saml"

    def __init__(self, request, workspace_slug, callback=None):
        workspace = Workspace.objects.filter(slug=workspace_slug).first()
        if workspace is None:
            raise AuthenticationException(
                error_code=AUTHENTICATION_ERROR_CODES["SAML_WORKSPACE_NOT_FOUND"],
                error_message="SAML_WORKSPACE_NOT_FOUND",
            )

        saml_configuration = WorkspaceAuthenticationSAML.objects.filter(workspace=workspace).first()
        if (
            saml_configuration is None
            or not saml_configuration.is_enabled
            or not saml_configuration.is_configured()
        ):
            raise AuthenticationException(
                error_code=AUTHENTICATION_ERROR_CODES["SAML_NOT_CONFIGURED"],
                error_message="SAML_NOT_CONFIGURED",
            )

        self.workspace = workspace
        self.saml_configuration = saml_configuration

        origin = f"""{"https" if request.is_secure() else "http"}://{request.get_host()}"""
        sp_entity_id = f"{origin}/auth/saml/{workspace_slug}/metadata/"
        acs_url = f"{origin}/auth/saml/{workspace_slug}/callback/"

        saml_settings = {
            "strict": True,
            "debug": django_settings.DEBUG,
            "sp": {
                "entityId": sp_entity_id,
                "assertionConsumerService": {"url": acs_url, "binding": POST_BINDING},
                "singleLogoutService": {"url": acs_url, "binding": REDIRECT_BINDING},
                "NameIDFormat": "urn:oasis:names:tc:SAML:1.1:nameid-format:emailAddress",
                "x509cert": "",
                "privateKey": "",
            },
            "idp": {
                "entityId": saml_configuration.idp_entity_id,
                "singleSignOnService": {"url": saml_configuration.idp_sso_url, "binding": REDIRECT_BINDING},
                "singleLogoutService": {
                    "url": saml_configuration.idp_slo_url or saml_configuration.idp_sso_url,
                    "binding": REDIRECT_BINDING,
                },
                "x509cert": saml_configuration.idp_x509_certificate,
            },
            "security": {
                "wantAssertionsSigned": True,
                "wantMessagesSigned": False,
                "authnRequestsSigned": False,
                "logoutRequestSigned": False,
                "logoutResponseSigned": False,
                "wantNameIdEncrypted": False,
            },
        }

        super().__init__(request=request, saml_settings=saml_settings, callback=callback)

    def _get_attribute(self, attributes, attribute_name, default=None):
        values = attributes.get(attribute_name) if attributes else None
        if values:
            return values[0]
        return default

    def build_user_data(self, attributes, name_id):
        email = self._get_attribute(attributes, self.saml_configuration.email_attribute, default=name_id)
        first_name = self._get_attribute(attributes, self.saml_configuration.first_name_attribute, default="")
        last_name = self._get_attribute(attributes, self.saml_configuration.last_name_attribute, default="")
        return {
            "email": email,
            "user": {
                "first_name": first_name,
                "last_name": last_name,
                "provider_id": name_id,
                "is_password_autoset": True,
            },
        }
