# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

# Third party imports
from rest_framework import status
from rest_framework.response import Response

# Module imports
from plane.app.permissions import ROLE, allow_permission
from plane.app.serializers import WorkspaceAuthenticationSAMLSerializer
from plane.app.views.base import BaseAPIView
from plane.db.models import Workspace, WorkspaceAuthenticationSAML


class WorkspaceAuthenticationSAMLEndpoint(BaseAPIView):
    """Lets workspace admins view and configure the workspace's SAML SSO settings."""

    @allow_permission([ROLE.ADMIN], level="WORKSPACE")
    def get(self, request, slug):
        workspace = Workspace.objects.get(slug=slug)
        saml_configuration, _ = WorkspaceAuthenticationSAML.objects.get_or_create(workspace=workspace)
        serializer = WorkspaceAuthenticationSAMLSerializer(saml_configuration)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @allow_permission([ROLE.ADMIN], level="WORKSPACE")
    def patch(self, request, slug):
        workspace = Workspace.objects.get(slug=slug)
        saml_configuration, _ = WorkspaceAuthenticationSAML.objects.get_or_create(workspace=workspace)
        serializer = WorkspaceAuthenticationSAMLSerializer(saml_configuration, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
