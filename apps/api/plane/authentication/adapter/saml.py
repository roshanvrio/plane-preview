# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

# Third party imports
from onelogin.saml2.auth import OneLogin_Saml2_Auth
from onelogin.saml2.settings import OneLogin_Saml2_Settings

from plane.authentication.adapter.error import (
    AUTHENTICATION_ERROR_CODES,
    AuthenticationException,
)

# Module imports
from .base import Adapter


def prepare_django_request(request):
    """Convert a Django/DRF request into the plain dict python3-saml expects."""
    return {
        "https": "on" if request.is_secure() else "off",
        "http_host": request.get_host(),
        "script_name": request.path,
        "get_data": request.GET.copy(),
        # python3-saml reads the raw POST body for the SAMLResponse/RelayState
        "post_data": request.POST.copy(),
    }


class SamlAdapter(Adapter):
    """Common interface for SAML 2.0 SP-initiated SSO. Unlike OAuth there is no
    token exchange - the IdP posts a signed assertion straight to the ACS URL."""

    provider = "saml"

    def __init__(self, request, saml_settings, callback=None):
        super().__init__(request=request, provider=self.provider, callback=callback)
        self.saml_settings = saml_settings
        try:
            self.auth = OneLogin_Saml2_Auth(prepare_django_request(request), self.saml_settings)
        except Exception:
            self.logger.warning("Error initializing SAML auth object")
            raise AuthenticationException(
                error_code=AUTHENTICATION_ERROR_CODES["SAML_PROVIDER_ERROR"],
                error_message="SAML_PROVIDER_ERROR",
            )

    def authentication_error_code(self):
        return "SAML_PROVIDER_ERROR"

    def get_sp_metadata(self):
        settings = OneLogin_Saml2_Settings(self.saml_settings, sp_validation_only=True)
        return settings.get_sp_metadata()

    def get_login_redirect_url(self, return_to=None):
        return self.auth.login(return_to=return_to)

    def get_logout_redirect_url(self, name_id=None, session_index=None, return_to=None):
        return self.auth.logout(name_id=name_id, session_index=session_index, return_to=return_to)

    def process_response(self):
        self.auth.process_response()
        errors = self.auth.get_errors()
        if errors or not self.auth.is_authenticated():
            self.logger.warning(
                "Error processing SAML response",
                extra={"errors": errors, "reason": self.auth.get_last_error_reason()},
            )
            raise AuthenticationException(
                error_code=AUTHENTICATION_ERROR_CODES["SAML_INVALID_RESPONSE"],
                error_message="SAML_INVALID_RESPONSE",
            )
        return self.auth.get_attributes(), self.auth.get_nameid()

    def get_user_token(self, data, headers=None):
        raise NotImplementedError

    def get_user_response(self):
        raise NotImplementedError

    def build_user_data(self, attributes, name_id):
        """Map raw SAML assertion attributes to the {"email", "user": {...}} shape
        the base Adapter expects. Attribute names differ per IdP, so subclasses
        that know the workspace's attribute mapping must implement this."""
        raise NotImplementedError

    def create_update_account(self, user):
        # SAML SSO has no access/refresh tokens to persist - the Account model
        # is OAuth specific, so intentionally a no-op here.
        return

    def authenticate(self):
        attributes, name_id = self.process_response()
        user_data = self.build_user_data(attributes=attributes, name_id=name_id)
        self.set_user_data(user_data)
        return self.complete_login_or_signup()
