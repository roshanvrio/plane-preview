/**
 * Copyright (c) 2023-present Plane Software, Inc. and contributors
 * SPDX-License-Identifier: AGPL-3.0-only
 * See the LICENSE file for details.
 */

import { useState } from "react";
import { useSearchParams } from "next/navigation";
import { KeyRound } from "lucide-react";
// plane imports
import { API_BASE_URL } from "@plane/constants";
import { Button } from "@plane/propel/button";
import { Input, OAuthButton } from "@plane/ui";

type Props = {
  actionText: string;
};

export function SSOSignInOption(props: Props) {
  const { actionText } = props;
  // query params
  const searchParams = useSearchParams();
  const next_path = searchParams.get("next_path");
  // states
  const [isExpanded, setIsExpanded] = useState(false);
  const [workspaceSlug, setWorkspaceSlug] = useState("");

  const handleContinue = () => {
    const slug = workspaceSlug.trim().toLowerCase();
    if (!slug) return;
    const query = next_path ? `?next_path=${encodeURIComponent(next_path)}` : "";
    window.location.assign(`${API_BASE_URL}/auth/saml/${encodeURIComponent(slug)}/${query}`);
  };

  if (!isExpanded) {
    return (
      <OAuthButton
        text={`${actionText} with SSO`}
        icon={<KeyRound className="h-[18px] w-[18px]" />}
        onClick={() => setIsExpanded(true)}
      />
    );
  }

  return (
    <div className="flex w-full flex-col gap-2">
      <Input
        id="sso-workspace-slug"
        name="sso-workspace-slug"
        type="text"
        value={workspaceSlug}
        onChange={(e) => setWorkspaceSlug(e.target.value)}
        placeholder="Enter your workspace URL"
        className="w-full rounded-md"
        onKeyDown={(e) => {
          if (e.key === "Enter") {
            e.preventDefault();
            handleContinue();
          }
        }}
        autoFocus
      />
      <Button variant="secondary" size="lg" onClick={handleContinue} disabled={!workspaceSlug.trim()}>
        Continue with SSO
      </Button>
    </div>
  );
}
