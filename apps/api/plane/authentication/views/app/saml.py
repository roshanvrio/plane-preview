# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

# Django imports
from django.http import HttpResponse, HttpResponseRedirect
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

# Module imports
from plane.authentication.adapter.error import (
    AUTHENTICATION_ERROR_CODES,
    AuthenticationException,
)
from plane.authentication.provider.saml.workspace_saml import WorkspaceSAMLProvider
from plane.authentication.utils.host import base_host
from plane.authentication.utils.login import user_login
from plane.authentication.utils.user_auth_workflow import post_user_auth_workflow
from plane.db.models import Workspace, WorkspaceMember
from plane.license.models import Instance
from plane.utils.path_validator import get_safe_redirect_url

WORKSPACE_MEMBER_ROLE = 15  # Member - see plane.app.permissions.workspace.ROLE_CHOICES


def _join_workspace_via_sso(workspace, user):
    """SAML login is scoped to a single workspace's IdP - a successful assertion
    is the access grant, so ensure membership exists instead of routing the
    user through the normal invite flow."""
    WorkspaceMember.objects.get_or_create(
        workspace=workspace, member=user, defaults={"role": WORKSPACE_MEMBER_ROLE, "is_active": True}
    )


class SAMLMetadataEndpoint(View):
    """Serves the SP metadata XML that a workspace admin uploads/pastes into their IdP."""

    def get(self, request, slug):
        try:
            provider = WorkspaceSAMLProvider(request=request, workspace_slug=slug)
            metadata = provider.get_sp_metadata()
            return HttpResponse(content=metadata, content_type="text/xml")
        except AuthenticationException as e:
            return HttpResponse(content=e.get_error_dict(), status=400)


class SAMLInitiateEndpoint(View):
    def get(self, request, slug):
        request.session["host"] = base_host(request=request, is_app=True)
        next_path = request.GET.get("next_path")
        if next_path:
            request.session["next_path"] = str(next_path)
        request.session["saml_workspace_slug"] = slug

        instance = Instance.objects.first()
        if instance is None or not instance.is_setup_done:
            exc = AuthenticationException(
                error_code=AUTHENTICATION_ERROR_CODES["INSTANCE_NOT_CONFIGURED"],
                error_message="INSTANCE_NOT_CONFIGURED",
            )
            params = exc.get_error_dict()
            url = get_safe_redirect_url(
                base_url=base_host(request=request, is_app=True), next_path=next_path, params=params
            )
            return HttpResponseRedirect(url)

        try:
            provider = WorkspaceSAMLProvider(request=request, workspace_slug=slug)
            redirect_url = provider.get_login_redirect_url()
            return HttpResponseRedirect(redirect_url)
        except AuthenticationException as e:
            params = e.get_error_dict()
            url = get_safe_redirect_url(
                base_url=base_host(request=request, is_app=True), next_path=next_path, params=params
            )
            return HttpResponseRedirect(url)


@method_decorator(csrf_exempt, name="dispatch")
class SAMLCallbackEndpoint(View):
    """Assertion Consumer Service (ACS) endpoint - the IdP POSTs the SAMLResponse
    here directly, so it cannot carry Django's CSRF token."""

    def post(self, request, slug):
        next_path = request.session.get("next_path")
        try:
            workspace = Workspace.objects.filter(slug=slug).first()
            if workspace is None:
                raise AuthenticationException(
                    error_code=AUTHENTICATION_ERROR_CODES["SAML_WORKSPACE_NOT_FOUND"],
                    error_message="SAML_WORKSPACE_NOT_FOUND",
                )

            def callback(user, is_signup, request):
                post_user_auth_workflow(user=user, is_signup=is_signup, request=request)
                _join_workspace_via_sso(workspace=workspace, user=user)

            provider = WorkspaceSAMLProvider(request=request, workspace_slug=slug, callback=callback)
            user = provider.authenticate()
            user_login(request=request, user=user, is_app=True)

            path = next_path if next_path else workspace.slug
            url = get_safe_redirect_url(base_url=base_host(request=request, is_app=True), next_path=path, params={})
            return HttpResponseRedirect(url)
        except AuthenticationException as e:
            params = e.get_error_dict()
            url = get_safe_redirect_url(
                base_url=base_host(request=request, is_app=True), next_path=next_path, params=params
            )
            return HttpResponseRedirect(url)
