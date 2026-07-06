/**
 * Copyright (c) 2023-present Plane Software, Inc. and contributors
 * SPDX-License-Identifier: AGPL-3.0-only
 * See the LICENSE file for details.
 */

export type TWorkspaceAuthenticationSAML = {
  readonly id: string;
  readonly workspace: string;
  is_enabled: boolean;
  idp_entity_id: string;
  idp_sso_url: string;
  idp_slo_url: string;
  idp_x509_certificate: string;
  email_attribute: string;
  first_name_attribute: string;
  last_name_attribute: string;
  readonly created_at: string;
  readonly updated_at: string;
};

export type TWorkspaceAuthenticationSAMLFormData = Partial<
  Pick<
    TWorkspaceAuthenticationSAML,
    | "is_enabled"
    | "idp_entity_id"
    | "idp_sso_url"
    | "idp_slo_url"
    | "idp_x509_certificate"
    | "email_attribute"
    | "first_name_attribute"
    | "last_name_attribute"
  >
>;
