/**
 * Copyright (c) 2023-present Plane Software, Inc. and contributors
 * SPDX-License-Identifier: AGPL-3.0-only
 * See the LICENSE file for details.
 */

import { useEffect, useState } from "react";
import { observer } from "mobx-react";
import { Controller, useForm } from "react-hook-form";
import useSWR from "swr";
// plane imports
import { API_BASE_URL, EUserPermissions, EUserPermissionsLevel } from "@plane/constants";
import { useTranslation } from "@plane/i18n";
import { Button } from "@plane/propel/button";
import { TOAST_TYPE, setToast } from "@plane/propel/toast";
import type { TWorkspaceAuthenticationSAMLFormData } from "@plane/types";
import { Input, TextArea, ToggleSwitch } from "@plane/ui";
import { cn } from "@plane/utils";
// hooks
import { useWorkspace } from "@/hooks/store/use-workspace";
import { useUserPermissions } from "@/hooks/store/user";
// services
import { workspaceSAMLService } from "@/services/workspace-saml.service";

const defaultValues: TWorkspaceAuthenticationSAMLFormData = {
  is_enabled: false,
  idp_entity_id: "",
  idp_sso_url: "",
  idp_slo_url: "",
  idp_x509_certificate: "",
  email_attribute: "email",
  first_name_attribute: "firstName",
  last_name_attribute: "lastName",
};

export const WorkspaceAuthenticationSAMLSettings = observer(function WorkspaceAuthenticationSAMLSettings() {
  // states
  const [isSubmitting, setIsSubmitting] = useState(false);
  // store hooks
  const { currentWorkspace } = useWorkspace();
  const { allowPermissions } = useUserPermissions();
  const { t } = useTranslation();
  // derived values
  const isAdmin = allowPermissions([EUserPermissions.ADMIN], EUserPermissionsLevel.WORKSPACE);
  const workspaceSlug = currentWorkspace?.slug;

  const { data: samlConfiguration, mutate } = useSWR(
    workspaceSlug ? `WORKSPACE_SAML_CONFIGURATION_${workspaceSlug}` : null,
    workspaceSlug ? () => workspaceSAMLService.fetchSAMLConfiguration(workspaceSlug) : null
  );

  const {
    handleSubmit,
    control,
    reset,
    formState: { errors },
  } = useForm<TWorkspaceAuthenticationSAMLFormData>({ defaultValues });

  useEffect(() => {
    if (samlConfiguration) reset(samlConfiguration);
  }, [samlConfiguration, reset]);

  const onSubmit = async (formData: TWorkspaceAuthenticationSAMLFormData) => {
    if (!workspaceSlug) return;
    setIsSubmitting(true);
    try {
      const updated = await workspaceSAMLService.updateSAMLConfiguration(workspaceSlug, formData);
      await mutate(updated, false);
      setToast({
        type: TOAST_TYPE.SUCCESS,
        title: t("workspace_settings.settings.authentication.toast.success"),
      });
    } catch {
      setToast({
        type: TOAST_TYPE.ERROR,
        title: t("workspace_settings.settings.authentication.toast.error"),
      });
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!workspaceSlug) return null;

  const acsUrl = `${API_BASE_URL}/auth/saml/${workspaceSlug}/callback/`;
  const spEntityId = `${API_BASE_URL}/auth/saml/${workspaceSlug}/metadata/`;

  return (
    <div className={cn("flex w-full flex-col gap-y-8", { "opacity-60": !isAdmin })}>
      <div className="flex items-center justify-between gap-4 rounded-md border border-subtle p-4">
        <div className="flex flex-col gap-1">
          <h4 className="text-body-sm-medium">{t("workspace_settings.settings.authentication.enable.title")}</h4>
          <p className="text-caption-sm-regular text-tertiary">
            {t("workspace_settings.settings.authentication.enable.description")}
          </p>
        </div>
        <Controller
          control={control}
          name="is_enabled"
          render={({ field: { value, onChange } }) => (
            <ToggleSwitch value={Boolean(value)} onChange={onChange} disabled={!isAdmin} size="sm" />
          )}
        />
      </div>

      <div className="flex flex-col gap-4">
        <h4 className="text-body-sm-semibold">
          {t("workspace_settings.settings.authentication.service_provider.heading")}
        </h4>
        <p className="text-caption-sm-regular text-tertiary">
          {t("workspace_settings.settings.authentication.service_provider.description")}
        </p>
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          <div className="flex flex-col gap-2">
            <h5 className="text-body-sm-medium text-tertiary">
              {t("workspace_settings.settings.authentication.service_provider.sp_entity_id")}
            </h5>
            <Input id="sp_entity_id" name="sp_entity_id" type="text" value={spEntityId} className="w-full" disabled />
          </div>
          <div className="flex flex-col gap-2">
            <h5 className="text-body-sm-medium text-tertiary">
              {t("workspace_settings.settings.authentication.service_provider.acs_url")}
            </h5>
            <Input id="acs_url" name="acs_url" type="text" value={acsUrl} className="w-full" disabled />
          </div>
        </div>
      </div>

      <div className="flex flex-col gap-4">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          <div className="flex flex-col gap-2">
            <h5 className="text-body-sm-medium text-tertiary">
              {t("workspace_settings.settings.authentication.idp_entity_id.title")}
            </h5>
            <Controller
              control={control}
              name="idp_entity_id"
              render={({ field: { value, onChange, ref } }) => (
                <Input
                  id="idp_entity_id"
                  name="idp_entity_id"
                  type="text"
                  value={value ?? ""}
                  onChange={onChange}
                  ref={ref}
                  hasError={Boolean(errors.idp_entity_id)}
                  placeholder={t("workspace_settings.settings.authentication.idp_entity_id.placeholder")}
                  className="w-full"
                  disabled={!isAdmin}
                />
              )}
            />
          </div>
          <div className="flex flex-col gap-2">
            <h5 className="text-body-sm-medium text-tertiary">
              {t("workspace_settings.settings.authentication.idp_sso_url.title")}
            </h5>
            <Controller
              control={control}
              name="idp_sso_url"
              render={({ field: { value, onChange, ref } }) => (
                <Input
                  id="idp_sso_url"
                  name="idp_sso_url"
                  type="text"
                  value={value ?? ""}
                  onChange={onChange}
                  ref={ref}
                  hasError={Boolean(errors.idp_sso_url)}
                  placeholder={t("workspace_settings.settings.authentication.idp_sso_url.placeholder")}
                  className="w-full"
                  disabled={!isAdmin}
                />
              )}
            />
          </div>
          <div className="flex flex-col gap-2">
            <h5 className="text-body-sm-medium text-tertiary">
              {t("workspace_settings.settings.authentication.idp_slo_url.title")}
            </h5>
            <Controller
              control={control}
              name="idp_slo_url"
              render={({ field: { value, onChange, ref } }) => (
                <Input
                  id="idp_slo_url"
                  name="idp_slo_url"
                  type="text"
                  value={value ?? ""}
                  onChange={onChange}
                  ref={ref}
                  placeholder={t("workspace_settings.settings.authentication.idp_slo_url.placeholder")}
                  className="w-full"
                  disabled={!isAdmin}
                />
              )}
            />
          </div>
        </div>
        <div className="flex flex-col gap-2">
          <h5 className="text-body-sm-medium text-tertiary">
            {t("workspace_settings.settings.authentication.idp_x509_certificate.title")}
          </h5>
          <Controller
            control={control}
            name="idp_x509_certificate"
            render={({ field: { value, onChange } }) => (
              <TextArea
                id="idp_x509_certificate"
                name="idp_x509_certificate"
                value={value ?? ""}
                onChange={onChange}
                placeholder={t("workspace_settings.settings.authentication.idp_x509_certificate.placeholder")}
                className="w-full font-mono text-caption-sm-regular"
                rows={6}
                disabled={!isAdmin}
              />
            )}
          />
        </div>
      </div>

      <div className="flex flex-col gap-4">
        <h4 className="text-body-sm-semibold">
          {t("workspace_settings.settings.authentication.attribute_mapping.heading")}
        </h4>
        <p className="text-caption-sm-regular text-tertiary">
          {t("workspace_settings.settings.authentication.attribute_mapping.description")}
        </p>
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
          <div className="flex flex-col gap-2">
            <h5 className="text-body-sm-medium text-tertiary">
              {t("workspace_settings.settings.authentication.attribute_mapping.email_attribute")}
            </h5>
            <Controller
              control={control}
              name="email_attribute"
              render={({ field: { value, onChange, ref } }) => (
                <Input
                  id="email_attribute"
                  name="email_attribute"
                  type="text"
                  value={value ?? ""}
                  onChange={onChange}
                  ref={ref}
                  className="w-full"
                  disabled={!isAdmin}
                />
              )}
            />
          </div>
          <div className="flex flex-col gap-2">
            <h5 className="text-body-sm-medium text-tertiary">
              {t("workspace_settings.settings.authentication.attribute_mapping.first_name_attribute")}
            </h5>
            <Controller
              control={control}
              name="first_name_attribute"
              render={({ field: { value, onChange, ref } }) => (
                <Input
                  id="first_name_attribute"
                  name="first_name_attribute"
                  type="text"
                  value={value ?? ""}
                  onChange={onChange}
                  ref={ref}
                  className="w-full"
                  disabled={!isAdmin}
                />
              )}
            />
          </div>
          <div className="flex flex-col gap-2">
            <h5 className="text-body-sm-medium text-tertiary">
              {t("workspace_settings.settings.authentication.attribute_mapping.last_name_attribute")}
            </h5>
            <Controller
              control={control}
              name="last_name_attribute"
              render={({ field: { value, onChange, ref } }) => (
                <Input
                  id="last_name_attribute"
                  name="last_name_attribute"
                  type="text"
                  value={value ?? ""}
                  onChange={onChange}
                  ref={ref}
                  className="w-full"
                  disabled={!isAdmin}
                />
              )}
            />
          </div>
        </div>
      </div>

      {isAdmin && (
        <div className="flex items-center justify-between py-2">
          <Button
            variant="primary"
            size="lg"
            onClick={(e) => {
              void handleSubmit(onSubmit)(e);
            }}
            loading={isSubmitting}
          >
            {isSubmitting ? t("updating") : t("workspace_settings.settings.authentication.title")}
          </Button>
        </div>
      )}
    </div>
  );
});
