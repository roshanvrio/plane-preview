# Generated manually for SAML SSO support

import uuid

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("db", "0121_alter_estimate_type"),
    ]

    operations = [
        migrations.CreateModel(
            name="WorkspaceAuthenticationSAML",
            fields=[
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "id",
                    models.UUIDField(
                        db_index=True, default=uuid.uuid4, editable=False, primary_key=True, serialize=False, unique=True
                    ),
                ),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("is_enabled", models.BooleanField(default=False)),
                ("idp_entity_id", models.CharField(blank=True, max_length=1000)),
                ("idp_sso_url", models.URLField(blank=True, max_length=1000)),
                ("idp_slo_url", models.URLField(blank=True, max_length=1000)),
                ("idp_x509_certificate", models.TextField(blank=True)),
                ("email_attribute", models.CharField(blank=True, default="email", max_length=255)),
                ("first_name_attribute", models.CharField(blank=True, default="firstName", max_length=255)),
                ("last_name_attribute", models.CharField(blank=True, default="lastName", max_length=255)),
                (
                    "created_by",
                    models.ForeignKey(
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_created_by",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    "updated_by",
                    models.ForeignKey(
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="%(class)s_updated_by",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    "workspace",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="saml_configuration",
                        to="db.workspace",
                    ),
                ),
            ],
            options={
                "verbose_name": "Workspace Authentication SAML",
                "verbose_name_plural": "Workspace Authentication SAMLs",
                "db_table": "workspace_authentication_samls",
                "ordering": ("-created_at",),
            },
        ),
    ]
