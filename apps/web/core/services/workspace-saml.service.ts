/**
 * Copyright (c) 2023-present Plane Software, Inc. and contributors
 * SPDX-License-Identifier: AGPL-3.0-only
 * See the LICENSE file for details.
 */

import { API_BASE_URL } from "@plane/constants";
import type { TWorkspaceAuthenticationSAML, TWorkspaceAuthenticationSAMLFormData } from "@plane/types";
// services
import { APIService } from "@/services/api.service";

export class WorkspaceSAMLService extends APIService {
  constructor() {
    super(API_BASE_URL);
  }

  async fetchSAMLConfiguration(workspaceSlug: string): Promise<TWorkspaceAuthenticationSAML> {
    return this.get(`/api/workspaces/${workspaceSlug}/authentication/saml/`)
      .then((response) => response?.data)
      .catch((error) => {
        throw error?.response?.data;
      });
  }

  async updateSAMLConfiguration(
    workspaceSlug: string,
    data: TWorkspaceAuthenticationSAMLFormData
  ): Promise<TWorkspaceAuthenticationSAML> {
    return this.patch(`/api/workspaces/${workspaceSlug}/authentication/saml/`, data)
      .then((response) => response?.data)
      .catch((error) => {
        throw error?.response?.data;
      });
  }
}

export const workspaceSAMLService = new WorkspaceSAMLService();
