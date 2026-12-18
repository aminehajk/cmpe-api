# Create a stage

This document is a step-by-step process to create an artifact. 
An artifact is a group of artifact archives (every artifact archive represent a stage)
an artifact archive is the physical representation of what will be deploy on each stage of the project.

The artifact archive will be stored in the dev repository after validation, and later moved to the appropriate repository after deployment in the corresponding environment.

## Create an Artifact

```bash
curl --request POST \
  --url https://cmpe-r-cmpe.apps.ssit-0it11c-000.cloud.cm-cic.fr/api/admin/projects/plan/1/build \
  --header 'Authorization: Bearer <JWT_TOKEN>' 
```

The expected response looks like : 

```json
{
	"plan_id": 1,
	"directory_path": "/volumes/artifacts/R-ABCD-test/1",
	"added_at": "2025-04-30T13:57:31.743000",
	"id": 1,
	"validated": false,
	"version": "1.1",
	"artifact_archives": []
}
```

## get an Artifact form

```bash
curl --request POST \
  --url https://cmpe-r-cmpe.apps.ssit-0it11c-000.cloud.cm-cic.fr/api/projects/plan/artifact/1/form \
  --header 'Authorization: Bearer <JWT_TOKEN>' 
```

The expected response looks like : 

```json
[
	{
		"service_id": 4,
		"iteration": 0,
		"variables": [
			{
				"label": "bucket_name",
				"service_variable": {
					"name": " cris-tf-mod-9_0-bucket_name",
					"type": "string",
					"description": "Name of the bucket (Final fqdn will be formatted as {ServiceClass}–{ROBIN}–{Site}–{BucketName})",
					"default": null,
					"required": true
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "storagepolicy",
				"service_variable": {
					"name": " cris-tf-mod-9_0-storagepolicy",
					"type": "string",
					"description": "Defines where data will be located. Possible values: 'RQT_LOCAL-SXB1', 'RQT_LOCAL-LIL1', 'RQT_LOCAL-LIL2', 'RQT_DISTRIBUE-SXB1-LIL1-LIL2', 'RQT_MIROIR-SXB1-LIL1', 'RQT_MIROIR-SXB1-LIL2', 'PROD_LOCAL-SXB1', 'PROD_LOCAL-LIL1', 'PROD_LOCAL-ONY1', 'PROD_MIROIR-SXB1-LIL1', 'PROD_MIROIR-SXB1-ONY1', 'PROD_MIROIR-LIL1-ONY1', 'PROD_DISTRIBUE-SXB1-LIL1-ONY1'",
					"default": null,
					"required": true
				},
				"validation": [
					{
						"condition": "${contains([RQT_LOCAL-SXB1, RQT_LOCAL-LIL1, RQT_LOCAL-LIL2, RQT_DISTRIBUE-SXB1-LIL1-LIL2, RQT_MIROIR-SXB1-LIL1, RQT_MIROIR-SXB1-LIL2, PROD_LOCAL-SXB1, PROD_LOCAL-LIL1, PROD_LOCAL-ONY1, PROD_MIROIR-SXB1-LIL1, PROD_MIROIR-SXB1-ONY1, PROD_MIROIR-LIL1-ONY1, PROD_DISTRIBUE-SXB1-LIL1-ONY1], var.cris-tf-mod-9_0-storagepolicy)}",
						"error_message": "Value ${var.cris-tf-mod-9_0-storagepolicy} not in list ['RQT_LOCAL-SXB1', 'RQT_LOCAL-LIL1', 'RQT_LOCAL-LIL2', 'RQT_DISTRIBUE-SXB1-LIL1-LIL2', 'RQT_MIROIR-SXB1-LIL1', 'RQT_MIROIR-SXB1-LIL2', 'PROD_LOCAL-SXB1', 'PROD_LOCAL-LIL1', 'PROD_LOCAL-ONY1', 'PROD_MIROIR-SXB1-LIL1', 'PROD_MIROIR-SXB1-ONY1', 'PROD_MIROIR-LIL1-ONY1', 'PROD_DISTRIBUE-SXB1-LIL1-ONY1']."
					}
				],
				"error_message": null
			},
			{
				"label": "serviceclass",
				"service_variable": {
					"name": " cris-tf-mod-9_0-serviceclass",
					"type": "string",
					"description": "Service class of the bucket.",
					"default": null,
					"required": true
				},
				"validation": [
					{
						"condition": "${contains([app, arc, bkp], lower(var.cris-tf-mod-9_0-serviceclass))}",
						"error_message": "Value ${var.cris-tf-mod-9_0-serviceclass} not in list ['app', 'arc', 'bkp']."
					}
				],
				"error_message": null
			},
			{
				"label": "robin",
				"service_variable": {
					"name": " cris-tf-mod-9_0-robin",
					"type": "string",
					"description": "ROBIN code associated to the bucket.",
					"default": null,
					"required": true
				},
				"validation": [
					{
						"condition": "${length(var.cris-tf-mod-9_0-robin) == 4}",
						"error_message": "ROBIN code is only 4 characters long."
					}
				],
				"error_message": null
			},
			{
				"label": "hardquota",
				"service_variable": {
					"name": " cris-tf-mod-9_0-hardquota",
					"type": "number",
					"description": "Size of the bucket (in GB).",
					"default": 1,
					"required": false
				},
				"validation": [
					{
						"condition": "${var.cris-tf-mod-9_0-hardquota >= 1 && var.cris-tf-mod-9_0-hardquota <= 1000}",
						"error_message": "Value is expected between 1 and 1000GB."
					}
				],
				"error_message": null
			},
			{
				"label": "origin",
				"service_variable": {
					"name": " cris-tf-mod-9_0-origin",
					"type": "string",
					"description": "SARA or RUBIS from which the bucket is required (SAxxxxxxxxxxxxx, RUBISxxxxxx).",
					"default": "",
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "var_roles",
				"service_variable": {
					"name": " cris-tf-mod-9_0-var_roles",
					"type": "string",
					"description": "Comma separated string of roles assigned to bucket user from list ['list', 'read', 'write', 'delete', 'full'].",
					"default": "read,list",
					"required": false
				},
				"validation": [
					{
						"condition": "${alltrue([for role in split(\",\", var.cris-tf-mod-9_0-var_roles) : contains([list, read, write, delete, full], lower(role))])}",
						"error_message": "Value ${var.cris-tf-mod-9_0-var_roles} not in list ['list', 'read', 'write', 'delete', 'full']."
					}
				],
				"error_message": null
			},
			{
				"label": "user",
				"service_variable": {
					"name": " cris-tf-mod-9_0-user",
					"type": "string",
					"description": "Name of the user account defined automatically at bucket creation.",
					"default": "",
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "email_receiver",
				"service_variable": {
					"name": " cris-tf-mod-9_0-email_receiver",
					"type": "string",
					"description": "Email address where access key et secret key will be sent.",
					"default": "",
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "endoflife",
				"service_variable": {
					"name": " cris-tf-mod-9_0-endoflife",
					"type": "string",
					"description": "End of life date with format YYYY-MM-DD.",
					"default": null,
					"required": true
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "versioning",
				"service_variable": {
					"name": " cris-tf-mod-9_0-versioning",
					"type": "bool",
					"description": "Does versioning need to be enabled ?",
					"default": false,
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "var_environment",
				"service_variable": {
					"name": " cris-tf-mod-9_0-var_environment",
					"type": "string",
					"description": "Environment where to create bucket.",
					"default": "rqt",
					"required": false
				},
				"validation": [
					{
						"condition": "${contains([prd, rqt], lower(var.cris-tf-mod-9_0-var_environment))}",
						"error_message": "Value ${var.cris-tf-mod-9_0-var_environment} not in list ['prd','rqt']."
					}
				],
				"error_message": null
			},
			{
				"label": "domain",
				"service_variable": {
					"name": " cris-tf-mod-9_0-domain",
					"type": "string",
					"description": "Domain use for bucket fqdn ",
					"default": "cm-cic.fr",
					"required": false
				},
				"validation": [
					{
						"condition": "${contains([cm-cic.fr], lower(var.cris-tf-mod-9_0-domain))}",
						"error_message": "Value ${var.cris-tf-mod-9_0-domain} not in list [cm-cic.fr]."
					}
				],
				"error_message": null
			},
			{
				"label": "objectlockingretention",
				"service_variable": {
					"name": " cris-tf-mod-9_0-objectlockingretention",
					"type": "number",
					"description": "Number of days during which object are locked and protected.",
					"default": 0,
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "resetkeys",
				"service_variable": {
					"name": " cris-tf-mod-9_0-resetkeys",
					"type": "bool",
					"description": "Do you need to generate a new access key secret key ?",
					"default": false,
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "softquota",
				"service_variable": {
					"name": " cris-tf-mod-9_0-softquota",
					"type": "number",
					"description": "Size in percent, only needed when updating quotas.",
					"default": 80,
					"required": false
				},
				"validation": [
					{
						"condition": "${var.cris-tf-mod-9_0-softquota >= 0 && var.cris-tf-mod-9_0-softquota <= 100}",
						"error_message": "Value is expected between 0 and 100%. Variable is only needed when updating quotas."
					}
				],
				"error_message": null
			},
			{
				"label": "bucket_fqdn",
				"service_variable": {
					"name": " cris-tf-mod-9_0-bucket_fqdn",
					"type": "string",
					"description": "Used only for getting and updating quotas or updating, getting and deleting a bucket.",
					"default": "",
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "bucket_fqdns",
				"service_variable": {
					"name": " cris-tf-mod-9_0-bucket_fqdns",
					"type": "string",
					"description": "Comma separated string with bucket FQDNs.",
					"default": "",
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "var_object",
				"service_variable": {
					"name": " cris-tf-mod-9_0-var_object",
					"type": "string",
					"description": "Object against which actions will be executed. Value from list ['bucket', 'roles', 'user', 'quotas', 'permissions']",
					"default": null,
					"required": true
				},
				"validation": [
					{
						"condition": "${contains([bucket, roles, user, quotas, permissions], lower(var.cris-tf-mod-9_0-var_object))}",
						"error_message": "Value ${var.cris-tf-mod-9_0-var_object} not in list ['bucket', 'roles', 'user', 'quotas', 'permissions']."
					}
				],
				"error_message": null
			},
			{
				"label": "var_operation",
				"service_variable": {
					"name": " cris-tf-mod-9_0-var_operation",
					"type": "string",
					"description": "Operation to realize on S3 object. Value from list ['get', 'create', 'update', 'delete', 'list']",
					"default": null,
					"required": true
				},
				"validation": [
					{
						"condition": "${contains([get, create, update, delete, list], lower(var.cris-tf-mod-9_0-var_operation))}",
						"error_message": "Value ${var.cris-tf-mod-9_0-var_operation} not in list ['get', 'create', 'update', 'delete', 'list']."
					}
				],
				"error_message": null
			},
			{
				"label": "aap_project_template_name",
				"service_variable": {
					"name": " cris-tf-mod-9_0-aap_project_template_name",
					"type": "string",
					"description": "Name to assign to AAP project and template",
					"default": "3000/3p00/3p30/cmpa/cmpa-play-s3bucket",
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "playbook_version",
				"service_variable": {
					"name": " cris-tf-mod-9_0-playbook_version",
					"type": "string",
					"description": "Version of the S3bucket playbook from Artifactory. format is `1.2.3`.",
					"default": "2.0.0",
					"required": false
				},
				"validation": [
					{
						"condition": "${can(regex(\"[0-9]{1,4}.[0-9]{1,4}.[0-9]{1,4}\", var.cris-tf-mod-9_0-playbook_version))}",
						"error_message": "The expected format is `1.2.3`."
					}
				],
				"error_message": null
			},
			{
				"label": "stage",
				"service_variable": {
					"name": " cris-tf-mod-9_0-stage",
					"type": "string",
					"description": "Stage used for deployment.",
					"default": "dev",
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "region",
				"service_variable": {
					"name": " cris-tf-mod-9_0-region",
					"type": "string",
					"description": "First letter of region used for deployment. Values are 's' or 'l'",
					"default": "s",
					"required": false
				},
				"validation": [
					{
						"condition": "${contains([s, l], lower(var.cris-tf-mod-9_0-region))}",
						"error_message": "Value ${var.cris-tf-mod-9_0-region} not in list ['s', 'l']."
					}
				],
				"error_message": null
			},
			{
				"label": "provider_ralf_address",
				"service_variable": {
					"name": " cris-tf-mod-9_0-provider_ralf_address",
					"type": "string",
					"description": "RALF provider URL (set directly in Terraform Enterprise)",
					"default": null,
					"required": true
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "provider_ralf_username",
				"service_variable": {
					"name": " cris-tf-mod-9_0-provider_ralf_username",
					"type": "string",
					"description": "RALF provider username (set directly in Terraform Enterprise)",
					"default": null,
					"required": true
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "provider_ralf_password",
				"service_variable": {
					"name": " cris-tf-mod-9_0-provider_ralf_password",
					"type": "string",
					"description": "RALF provider user password (set directly in Terraform Enterprise)",
					"default": null,
					"required": true
				},
				"validation": null,
				"error_message": null
			}
		]
	},
	{
		"service_id": 4,
		"iteration": 1,
		"variables": [
			{
				"label": "bucket_name",
				"service_variable": {
					"name": " cris-tf-mod-9_1-bucket_name",
					"type": "string",
					"description": "Name of the bucket (Final fqdn will be formatted as {ServiceClass}–{ROBIN}–{Site}–{BucketName})",
					"default": null,
					"required": true
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "storagepolicy",
				"service_variable": {
					"name": " cris-tf-mod-9_1-storagepolicy",
					"type": "string",
					"description": "Defines where data will be located. Possible values: 'RQT_LOCAL-SXB1', 'RQT_LOCAL-LIL1', 'RQT_LOCAL-LIL2', 'RQT_DISTRIBUE-SXB1-LIL1-LIL2', 'RQT_MIROIR-SXB1-LIL1', 'RQT_MIROIR-SXB1-LIL2', 'PROD_LOCAL-SXB1', 'PROD_LOCAL-LIL1', 'PROD_LOCAL-ONY1', 'PROD_MIROIR-SXB1-LIL1', 'PROD_MIROIR-SXB1-ONY1', 'PROD_MIROIR-LIL1-ONY1', 'PROD_DISTRIBUE-SXB1-LIL1-ONY1'",
					"default": null,
					"required": true
				},
				"validation": [
					{
						"condition": "${contains([RQT_LOCAL-SXB1, RQT_LOCAL-LIL1, RQT_LOCAL-LIL2, RQT_DISTRIBUE-SXB1-LIL1-LIL2, RQT_MIROIR-SXB1-LIL1, RQT_MIROIR-SXB1-LIL2, PROD_LOCAL-SXB1, PROD_LOCAL-LIL1, PROD_LOCAL-ONY1, PROD_MIROIR-SXB1-LIL1, PROD_MIROIR-SXB1-ONY1, PROD_MIROIR-LIL1-ONY1, PROD_DISTRIBUE-SXB1-LIL1-ONY1], var.cris-tf-mod-9_1-storagepolicy)}",
						"error_message": "Value ${var.cris-tf-mod-9_1-storagepolicy} not in list ['RQT_LOCAL-SXB1', 'RQT_LOCAL-LIL1', 'RQT_LOCAL-LIL2', 'RQT_DISTRIBUE-SXB1-LIL1-LIL2', 'RQT_MIROIR-SXB1-LIL1', 'RQT_MIROIR-SXB1-LIL2', 'PROD_LOCAL-SXB1', 'PROD_LOCAL-LIL1', 'PROD_LOCAL-ONY1', 'PROD_MIROIR-SXB1-LIL1', 'PROD_MIROIR-SXB1-ONY1', 'PROD_MIROIR-LIL1-ONY1', 'PROD_DISTRIBUE-SXB1-LIL1-ONY1']."
					}
				],
				"error_message": null
			},
			{
				"label": "serviceclass",
				"service_variable": {
					"name": " cris-tf-mod-9_1-serviceclass",
					"type": "string",
					"description": "Service class of the bucket.",
					"default": null,
					"required": true
				},
				"validation": [
					{
						"condition": "${contains([app, arc, bkp], lower(var.cris-tf-mod-9_1-serviceclass))}",
						"error_message": "Value ${var.cris-tf-mod-9_1-serviceclass} not in list ['app', 'arc', 'bkp']."
					}
				],
				"error_message": null
			},
			{
				"label": "robin",
				"service_variable": {
					"name": " cris-tf-mod-9_1-robin",
					"type": "string",
					"description": "ROBIN code associated to the bucket.",
					"default": null,
					"required": true
				},
				"validation": [
					{
						"condition": "${length(var.cris-tf-mod-9_1-robin) == 4}",
						"error_message": "ROBIN code is only 4 characters long."
					}
				],
				"error_message": null
			},
			{
				"label": "hardquota",
				"service_variable": {
					"name": " cris-tf-mod-9_1-hardquota",
					"type": "number",
					"description": "Size of the bucket (in GB).",
					"default": 1,
					"required": false
				},
				"validation": [
					{
						"condition": "${var.cris-tf-mod-9_1-hardquota >= 1 && var.cris-tf-mod-9_1-hardquota <= 1000}",
						"error_message": "Value is expected between 1 and 1000GB."
					}
				],
				"error_message": null
			},
			{
				"label": "origin",
				"service_variable": {
					"name": " cris-tf-mod-9_1-origin",
					"type": "string",
					"description": "SARA or RUBIS from which the bucket is required (SAxxxxxxxxxxxxx, RUBISxxxxxx).",
					"default": "",
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "var_roles",
				"service_variable": {
					"name": " cris-tf-mod-9_1-var_roles",
					"type": "string",
					"description": "Comma separated string of roles assigned to bucket user from list ['list', 'read', 'write', 'delete', 'full'].",
					"default": "read,list",
					"required": false
				},
				"validation": [
					{
						"condition": "${alltrue([for role in split(\",\", var.cris-tf-mod-9_1-var_roles) : contains([list, read, write, delete, full], lower(role))])}",
						"error_message": "Value ${var.cris-tf-mod-9_1-var_roles} not in list ['list', 'read', 'write', 'delete', 'full']."
					}
				],
				"error_message": null
			},
			{
				"label": "user",
				"service_variable": {
					"name": " cris-tf-mod-9_1-user",
					"type": "string",
					"description": "Name of the user account defined automatically at bucket creation.",
					"default": "",
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "email_receiver",
				"service_variable": {
					"name": " cris-tf-mod-9_1-email_receiver",
					"type": "string",
					"description": "Email address where access key et secret key will be sent.",
					"default": "",
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "endoflife",
				"service_variable": {
					"name": " cris-tf-mod-9_1-endoflife",
					"type": "string",
					"description": "End of life date with format YYYY-MM-DD.",
					"default": null,
					"required": true
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "versioning",
				"service_variable": {
					"name": " cris-tf-mod-9_1-versioning",
					"type": "bool",
					"description": "Does versioning need to be enabled ?",
					"default": false,
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "var_environment",
				"service_variable": {
					"name": " cris-tf-mod-9_1-var_environment",
					"type": "string",
					"description": "Environment where to create bucket.",
					"default": "rqt",
					"required": false
				},
				"validation": [
					{
						"condition": "${contains([prd, rqt], lower(var.cris-tf-mod-9_1-var_environment))}",
						"error_message": "Value ${var.cris-tf-mod-9_1-var_environment} not in list ['prd','rqt']."
					}
				],
				"error_message": null
			},
			{
				"label": "domain",
				"service_variable": {
					"name": " cris-tf-mod-9_1-domain",
					"type": "string",
					"description": "Domain use for bucket fqdn ",
					"default": "cm-cic.fr",
					"required": false
				},
				"validation": [
					{
						"condition": "${contains([cm-cic.fr], lower(var.cris-tf-mod-9_1-domain))}",
						"error_message": "Value ${var.cris-tf-mod-9_1-domain} not in list [cm-cic.fr]."
					}
				],
				"error_message": null
			},
			{
				"label": "objectlockingretention",
				"service_variable": {
					"name": " cris-tf-mod-9_1-objectlockingretention",
					"type": "number",
					"description": "Number of days during which object are locked and protected.",
					"default": 0,
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "resetkeys",
				"service_variable": {
					"name": " cris-tf-mod-9_1-resetkeys",
					"type": "bool",
					"description": "Do you need to generate a new access key secret key ?",
					"default": false,
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "softquota",
				"service_variable": {
					"name": " cris-tf-mod-9_1-softquota",
					"type": "number",
					"description": "Size in percent, only needed when updating quotas.",
					"default": 80,
					"required": false
				},
				"validation": [
					{
						"condition": "${var.cris-tf-mod-9_1-softquota >= 0 && var.cris-tf-mod-9_1-softquota <= 100}",
						"error_message": "Value is expected between 0 and 100%. Variable is only needed when updating quotas."
					}
				],
				"error_message": null
			},
			{
				"label": "bucket_fqdn",
				"service_variable": {
					"name": " cris-tf-mod-9_1-bucket_fqdn",
					"type": "string",
					"description": "Used only for getting and updating quotas or updating, getting and deleting a bucket.",
					"default": "",
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "bucket_fqdns",
				"service_variable": {
					"name": " cris-tf-mod-9_1-bucket_fqdns",
					"type": "string",
					"description": "Comma separated string with bucket FQDNs.",
					"default": "",
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "var_object",
				"service_variable": {
					"name": " cris-tf-mod-9_1-var_object",
					"type": "string",
					"description": "Object against which actions will be executed. Value from list ['bucket', 'roles', 'user', 'quotas', 'permissions']",
					"default": null,
					"required": true
				},
				"validation": [
					{
						"condition": "${contains([bucket, roles, user, quotas, permissions], lower(var.cris-tf-mod-9_1-var_object))}",
						"error_message": "Value ${var.cris-tf-mod-9_1-var_object} not in list ['bucket', 'roles', 'user', 'quotas', 'permissions']."
					}
				],
				"error_message": null
			},
			{
				"label": "var_operation",
				"service_variable": {
					"name": " cris-tf-mod-9_1-var_operation",
					"type": "string",
					"description": "Operation to realize on S3 object. Value from list ['get', 'create', 'update', 'delete', 'list']",
					"default": null,
					"required": true
				},
				"validation": [
					{
						"condition": "${contains([get, create, update, delete, list], lower(var.cris-tf-mod-9_1-var_operation))}",
						"error_message": "Value ${var.cris-tf-mod-9_1-var_operation} not in list ['get', 'create', 'update', 'delete', 'list']."
					}
				],
				"error_message": null
			},
			{
				"label": "aap_project_template_name",
				"service_variable": {
					"name": " cris-tf-mod-9_1-aap_project_template_name",
					"type": "string",
					"description": "Name to assign to AAP project and template",
					"default": "3000/3p00/3p30/cmpa/cmpa-play-s3bucket",
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "playbook_version",
				"service_variable": {
					"name": " cris-tf-mod-9_1-playbook_version",
					"type": "string",
					"description": "Version of the S3bucket playbook from Artifactory. format is `1.2.3`.",
					"default": "2.0.0",
					"required": false
				},
				"validation": [
					{
						"condition": "${can(regex(\"[0-9]{1,4}.[0-9]{1,4}.[0-9]{1,4}\", var.cris-tf-mod-9_1-playbook_version))}",
						"error_message": "The expected format is `1.2.3`."
					}
				],
				"error_message": null
			},
			{
				"label": "stage",
				"service_variable": {
					"name": " cris-tf-mod-9_1-stage",
					"type": "string",
					"description": "Stage used for deployment.",
					"default": "dev",
					"required": false
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "region",
				"service_variable": {
					"name": " cris-tf-mod-9_1-region",
					"type": "string",
					"description": "First letter of region used for deployment. Values are 's' or 'l'",
					"default": "s",
					"required": false
				},
				"validation": [
					{
						"condition": "${contains([s, l], lower(var.cris-tf-mod-9_1-region))}",
						"error_message": "Value ${var.cris-tf-mod-9_1-region} not in list ['s', 'l']."
					}
				],
				"error_message": null
			},
			{
				"label": "provider_ralf_address",
				"service_variable": {
					"name": " cris-tf-mod-9_1-provider_ralf_address",
					"type": "string",
					"description": "RALF provider URL (set directly in Terraform Enterprise)",
					"default": null,
					"required": true
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "provider_ralf_username",
				"service_variable": {
					"name": " cris-tf-mod-9_1-provider_ralf_username",
					"type": "string",
					"description": "RALF provider username (set directly in Terraform Enterprise)",
					"default": null,
					"required": true
				},
				"validation": null,
				"error_message": null
			},
			{
				"label": "provider_ralf_password",
				"service_variable": {
					"name": " cris-tf-mod-9_1-provider_ralf_password",
					"type": "string",
					"description": "RALF provider user password (set directly in Terraform Enterprise)",
					"default": null,
					"required": true
				},
				"validation": null,
				"error_message": null
			}
		]
	}
]
```
## Create an Artifact archive (stage)

```bash
curl --request POST \
  --url https://cmpe-r-cmpe.apps.ssit-0it11c-000.cloud.cm-cic.fr/api/projects/plan/artifact/1/create/SDEV \
  --header 'Authorization: Bearer <JWT_TOKEN>' \
  --header 'Content-Type: application/json' \
  --data '{
    "cris-tf-mod-9_0-bucket_name": "rhel9-deployment",
    "cris-tf-mod-9_0-storagepolicy": "RQT_LOCAL-SXB1",
    "cris-tf-mod-9_0-serviceclass": "demo rhel9 deployment",
    "cris-tf-mod-9_0-robin": "default",
    "cris-tf-mod-9_0-hardquota": 50,
    "cris-tf-mod-9_0-origin": "SA123456789",
    "cris-tf-mod-9_0-user": "demo_rhel9_machine",
    "cris-tf-mod-9_0-var_roles": "read,write",
    "cris-tf-mod-9_0-email_receiver": "core@example.com",
    "cris-tf-mod-9_0-endoflife": "2025-12-31",
    "cris-tf-mod-9_0-versioning": true,
    "cris-tf-mod-9_0-var_environment": "prod",
    "cris-tf-mod-9_0-domain": ["cm-cic.fr"],
    "cris-tf-mod-9_0-objectlockingretention": 365,
    "cris-tf-mod-9_0-resetkeys": false,
    "cris-tf-mod-9_0-softquota": 80,
    "cris-tf-mod-9_0-bucket_fqdn": "demo-rhel9-deployment.cm-cic.fr",
    "cris-tf-mod-9_0-bucket_fqdns": "demo-rhel9-deployment.cm-cic.fr,other-bucket.cm-cic.fr",
    "cris-tf-mod-9_0-var_object": "bucket",
    "cris-tf-mod-9_0-var_operation": "create",
    "cris-tf-mod-9_0-stage": "dev",
    "cris-tf-mod-9_0-region": "s",
    "cris-tf-mod-9_0-provider_ralf_address": "https://ralf-provider.example.com",
    "cris-tf-mod-9_0-provider_ralf_username": "ralf_user",
    "cris-tf-mod-9_0-provider_ralf_password": "secret_password",
    "cris-tf-mod-9_0-playbook_version": "2.0.0",
    "cris-tf-mod-9_1-bucket_name": "rhel9-deployment",
    "cris-tf-mod-9_1-storagepolicy": "RQT_LOCAL-LIL1",
    "cris-tf-mod-9_1-serviceclass": "demo rhel9 deployment",
    "cris-tf-mod-9_1-robin": "default",
    "cris-tf-mod-9_1-hardquota": 50,
    "cris-tf-mod-9_1-origin": "RUBIS123456",
    "cris-tf-mod-9_1-user": "demo_rhel9_machine",
    "cris-tf-mod-9_1-var_roles": "read,full",
    "cris-tf-mod-9_1-email_receiver": "core@example.com",
    "cris-tf-mod-9_1-endoflife": "2025-12-31",
    "cris-tf-mod-9_1-versioning": true,
    "cris-tf-mod-9_1-var_environment": "prod",
    "cris-tf-mod-9_1-domain": ["cm-cic.fr"],
    "cris-tf-mod-9_1-objectlockingretention": 365,
    "cris-tf-mod-9_1-resetkeys": false,
    "cris-tf-mod-9_1-softquota": 80,
    "cris-tf-mod-9_1-bucket_fqdn": "demo-rhel9-deployment.cm-cic.fr",
    "cris-tf-mod-9_1-bucket_fqdns": "demo-rhel9-deployment.cm-cic.fr,other-bucket.cm-cic.fr",
    "cris-tf-mod-9_1-var_object": "bucket",
    "cris-tf-mod-9_1-var_operation": "create",
    "cris-tf-mod-9_1-stage": "dev",
    "cris-tf-mod-9_1-region": "s",
    "cris-tf-mod-9_1-provider_ralf_address": "https://ralf-provider.example.com",
    "cris-tf-mod-9_1-provider_ralf_username": "ralf_user",
    "cris-tf-mod-9_1-provider_ralf_password": "secret_password",
    "cris-tf-mod-9_1-playbook_version": "2.0.0"
}'

```

The expected response looks like : 

```json
{
	"stage": "SDEV",
	"added_at": "2025-04-30T13:57:31.743000",
	"id": 1,
	"input_request": {
		"cris-tf-mod-9_0-bucket_name": "rhel9-deployment",
		"cris-tf-mod-9_0-storagepolicy": "RQT_LOCAL-SXB1",
		"cris-tf-mod-9_0-serviceclass": "demo rhel9 deployment",
		"cris-tf-mod-9_0-robin": "default",
		"cris-tf-mod-9_0-hardquota": 50,
		"cris-tf-mod-9_0-origin": "SA123456789",
		"cris-tf-mod-9_0-user": "demo_rhel9_machine",
		"cris-tf-mod-9_0-var_roles": "read,write",
		"cris-tf-mod-9_0-email_receiver": "core@example.com",
		"cris-tf-mod-9_0-endoflife": "2025-12-31",
		"cris-tf-mod-9_0-versioning": true,
		"cris-tf-mod-9_0-var_environment": "prod",
		"cris-tf-mod-9_0-domain": [
			"cm-cic.fr"
		],
		"cris-tf-mod-9_0-objectlockingretention": 365,
		"cris-tf-mod-9_0-resetkeys": false,
		"cris-tf-mod-9_0-softquota": 80,
		"cris-tf-mod-9_0-bucket_fqdn": "demo-rhel9-deployment.cm-cic.fr",
		"cris-tf-mod-9_0-bucket_fqdns": "demo-rhel9-deployment.cm-cic.fr,other-bucket.cm-cic.fr",
		"cris-tf-mod-9_0-var_object": "bucket",
		"cris-tf-mod-9_0-var_operation": "create",
		"cris-tf-mod-9_0-stage": "dev",
		"cris-tf-mod-9_0-region": "s",
		"cris-tf-mod-9_0-provider_ralf_address": "https://ralf-provider.example.com",
		"cris-tf-mod-9_0-provider_ralf_username": "ralf_user",
		"cris-tf-mod-9_0-provider_ralf_password": "secret_password",
		"cris-tf-mod-9_0-playbook_version": "2.0.0",
		"cris-tf-mod-9_1-bucket_name": "rhel9-deployment",
		"cris-tf-mod-9_1-storagepolicy": "RQT_LOCAL-LIL1",
		"cris-tf-mod-9_1-serviceclass": "demo rhel9 deployment",
		"cris-tf-mod-9_1-robin": "default",
		"cris-tf-mod-9_1-hardquota": 50,
		"cris-tf-mod-9_1-origin": "RUBIS123456",
		"cris-tf-mod-9_1-user": "demo_rhel9_machine",
		"cris-tf-mod-9_1-var_roles": "read,full",
		"cris-tf-mod-9_1-email_receiver": "core@example.com",
		"cris-tf-mod-9_1-endoflife": "2025-12-31",
		"cris-tf-mod-9_1-versioning": true,
		"cris-tf-mod-9_1-var_environment": "prod",
		"cris-tf-mod-9_1-domain": [
			"cm-cic.fr"
		],
		"cris-tf-mod-9_1-objectlockingretention": 365,
		"cris-tf-mod-9_1-resetkeys": false,
		"cris-tf-mod-9_1-softquota": 80,
		"cris-tf-mod-9_1-bucket_fqdn": "demo-rhel9-deployment.cm-cic.fr",
		"cris-tf-mod-9_1-bucket_fqdns": "demo-rhel9-deployment.cm-cic.fr,other-bucket.cm-cic.fr",
		"cris-tf-mod-9_1-var_object": "bucket",
		"cris-tf-mod-9_1-var_operation": "create",
		"cris-tf-mod-9_1-stage": "dev",
		"cris-tf-mod-9_1-region": "s",
		"cris-tf-mod-9_1-provider_ralf_address": "https://ralf-provider.example.com",
		"cris-tf-mod-9_1-provider_ralf_username": "ralf_user",
		"cris-tf-mod-9_1-provider_ralf_password": "secret_password",
		"cris-tf-mod-9_1-playbook_version": "2.0.0"
	},
	"artifactory_url": null,
	"artifact_id": 1,
	"updated_at": "2025-04-30T13:57:31.743000"
}
```
Repeat the same POST request to different stages

## validate the artifact
After validation the artifact archive will be pushed to dev repository

```bash
curl --request POST \
  --url https://cmpe-r-cmpe.apps.ssit-0it11c-000.cloud.cm-cic.fr/api/admin/projects/plan/artifact/1/validate \
  --header 'Authorization: Bearer <JWT_TOKEN> \
```

## Conclusion

With this protocol, we created :
- an artifact
- an archive ( the real artifact for artifactory)
and then we validated the artifact to push the archive into dev repository
The next step is to deploy the artifact on a stage :
- [4_DEPLOY.md](4_DEPLOY.md)