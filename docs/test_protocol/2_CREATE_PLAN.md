# Create a plan

This document is a step-by-step process to create a plan. A plan is the 
representation of the collection of services that will be used to create the
project artifact.


## 1. Create a service
Here we're in a test environment, so the artifactory_url is uat-repo
```bash
curl --request POST \
  --url https://cmpe-r-cmpe.apps.ssit-0it11c-000.cloud.cm-cic.fr/api/admin/services/ \
  --header 'Authorization: Bearer <JWT_TOKEN>' \
  --header 'Content-Type: application/json' \
  --data '{
    "stage": "PRD",
    "pipeline": "internal-terraform",
    "tool": "Ansible",
    "platform": "BareMetal",
    "name": "cris-tf-mod-9",
    "category": "Compute",
    "owner_team_name": "3P30",
    "version": "1.0.1",
    "input_form": [{}],
    "artifactory_url": "https://uat-repo.cm-cic.fr/artifactory/internal-terraform-prd/modules/r-cmpa-test-pipelines-terraform-1.0.1.tar.gz"
}'
```

The expected response looks like : 
```json
{
	"stage": "PRD",
	"pipeline": "internal-terraform",
	"version": "1.0.1",
	"added_at": "2025-04-30T13:57:31.743000",
	"updated_at": "2025-04-30T13:57:31.743000",
	"artifactory_url": "https://uat-repo.cm-cic.fr/artifactory/internal-terraform-prd/modules/r-cmpa-test-pipelines-terraform-1.0.1.tar.gz",
	"tool": "Ansible",
	"platform": "BareMetal",
	"name": " cris-tf-mod-9",
	"category": "Compute",
	"owner_team_name": "3P30",
	"id": 4
}
```

## 3. Create a project plan

```bash
curl --request POST \
  --url https://cmpe-r-cmpe.apps.ssit-0it11c-000.cloud.cm-cic.fr/api/admin/projects/2/plan \
  --header 'Authorization: Bearer <JWT_TOKEN>' \
  --header 'Content-Type: application/json' \
  --data '[{"id": 4,"count": 2}]'
```


The expected response looks like : 
```json
{
	"project_id": 2,
	"added_at": "2025-04-30T13:57:31.743000",
	"updated_at": "2025-04-30T13:57:31.743000",
	"id": 1,
	"services": [
		{
			"service": {
				"stage": "PRD",
				"pipeline": "internal-terraform",
				"version": "1.0.1",
				"added_at": "2025-04-30T13:57:31.743000",
				"updated_at": "2025-04-30T13:57:31.743000",
				"artifactory_url": "https://uat-repo.cm-cic.fr/artifactory/internal-terraform-prd/modules/r-cmpa-test-pipelines-terraform-1.0.1.tar.gz",
				"tool": "Ansible",
				"platform": "BareMetal",
				"name": " cris-tf-mod-9",
				"category": "Compute",
				"owner_team_name": "3P30",
				"id": 4
			},
			"count": 2
		}
	]
}
```

## 4. Conclusion

With this protocol, we created a service and a simple plan for a project that will be used as base for the creation of the artifact that will be deploy next :
- [3_CREATE_ARTIFACT.md](3_CREATE_ARTIFACT.md)