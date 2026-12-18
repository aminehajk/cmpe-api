# Create a project

This document is a step-by-step process to create a project :
- Create a team
- Create an allowed team
- create a robin application
- Create a Project
## 1. Administrator 

### 1. Create a **Team** record :

```bash
curl --request POST \
  --url https://cmpe-r-cmpe.apps.ssit-0it11c-000.cloud.cm-cic.fr/api/admin/teams/ \
  --header 'Authorization: Bearer <JWT_TOKEN>' \
  --header 'Content-Type: application/json' \
  --data '{
  "name": "3P30"
}'
```
Replace <JWT_TOKEN> with your actual JWT token.
The expected response looks like : 
```json
{
  "name": "3P30",
  "added_at": "2024-08-14T12:22:44.078025",
  "updated_at": "2024-08-14T12:22:44.078025"
}
```

### 2. Create an **Allowed Team** record

```bash
curl --request POST \
  --url https://cmpe-r-cmpe.apps.ssit-0it11c-000.cloud.cm-cic.fr/api/admin/allowed_teams/ \
  --header 'Authorization: Bearer <JWT_TOKEN>' \
  --header 'Content-Type: application/json' \
  --data '{
  "code": "3P30"
}'
```

The expected response looks like : 
```json
{
  "code": "3P30",
  "added_at": "2024-08-14T12:24:38.278757",
  "updated_at": "2024-08-14T12:24:38.278757"
}
```

### 3. Create a **Robin Application** record

```bash
curl --request POST \
  --url https://cmpe-r-cmpe.apps.ssit-0it11c-000.cloud.cm-cic.fr/api/admin/robins/ \
  --header 'Authorization: Bearer <JWT_TOKEN>' \
  --header 'Content-Type: application/json' \
  --data '{
  "name": "ABCD",
  "description": "desc ABCD",
  "astro_team_name": "3P30"
}'
```

The expected response looks like : 
```json
{
	"added_at": "2025-04-30T12:28:53.547000",
	"updated_at": "2025-04-30T12:28:53.547000",
	"name": "ABCD",
	"description": "desc ABCD",
	"astro_team_name": "3P30"
}
```

## 2. User

The user need to know the following data before creating a project :
- Astro Team name
- Robin Application name

Additional non controled data :
- administration_group
- distribution_list
- ad_organizational_unit
- ci_service_account


### 1. Create a Project 

Due to missing user access, the following attributes are filled with data given through admin access :
- `owner_team_name`
- `responsible_team_name`
- `owner_robin_application_name`
- `responsible_robin_application_name`

```bash
curl --request POST \
  --url https://cmpe-r-cmpe.apps.ssit-0it11c-000.cloud.cm-cic.fr/api/admin/projects/ \
  --header 'Authorization: Bearer <JWT_TOKEN>' \
  --header 'Content-Type: application/json' \
  --data '{
  "type": "APP",
  "suffix": "test",
  "description": "test project",
  "administration_group": "ad_group",
  "distribution_list": "distrib_list",
  "ad_organizational_unit": "ad_organization",
  "ci_service_account": "ci-service",
  "responsible_team_name": "3P30",
  "responsible_robin_name": "ABCD"
}'
```

The expected response looks like : 
```json
{
	"id": 2,
	"name": "R-ABCD-test",
	"deleted": false,
	"type": "APP",
	"suffix": "test",
	"description": "test project",
	"administration_group": "ad_group",
	"distribution_list": "distrib_list",
	"ad_organizational_unit": "ad_organization",
	"ci_service_account": "ci-service",
	"responsible_team_name": "3P30",
	"responsible_robin_name": "ABCD",
	"added_at": "2025-04-30T13:57:31.743000",
	"updated_at": "2025-04-30T13:57:31.743000",
	"created_by": "HAJKHLMO",
	"last_updated_by": "HAJKHLMO"
}
```

### 2. List projects as verification

```bash
curl --request GET \
  --url https://cmpe-r-cmpe.apps.ssit-0it11c-000.cloud.cm-cic.fr/api/admin/projects/ \
  --header 'Authorization: Bearer <JWT_TOKEN>' \
  --header 'Content-Type: application/json'
```

The expected response looks like : 
```json
[
	{
		"id": 1,
		"name": "R-CRIS-PRAR",
		"deleted": false,
		"type": "APP",
		"suffix": "PRAR",
		"description": "Tests PgSQL CRIS",
		"administration_group": "catalog_services",
		"distribution_list": "LDPTEC3P30",
		"ad_organizational_unit": "OU=SERVERS,OU=BDDOPEN,OU=SYSTEME,DC=cm-cic,DC=fr",
		"ci_service_account": "EI_CICD_CRIS",
		"responsible_team_name": "3P30",
		"responsible_robin_name": "CRIS",
		"added_at": "2025-04-30T13:57:31.743000",
		"updated_at": "2025-04-30T13:57:31.743000",
		"created_by": "HEINISJO",
		"last_updated_by": "HEINISJO"
	},
	{
		"id": 2,
		"name": "R-ABCD-test",
		"deleted": false,
		"type": "APP",
		"suffix": "test",
		"description": "test project",
		"administration_group": "ad_group",
		"distribution_list": "distrib_list",
		"ad_organizational_unit": "ad_organization",
		"ci_service_account": "ci-service",
		"responsible_team_name": "3P30",
		"responsible_robin_name": "ABCD",
		"added_at": "2025-04-30T13:57:31.743000",
		"updated_at": "2025-04-30T13:57:31.743000",
		"created_by": "HAJKHLMO",
		"last_updated_by": "HAJKHLMO"
	}
]
```

## 3. Conclusion

By following these protocol, we obtain one project that we could use as a base of the next protocol :
- [2_CREATE_PLAN.md](2_CREATE_PLAN.md]