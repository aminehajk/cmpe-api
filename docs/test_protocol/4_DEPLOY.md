### 1. Deploy on a specific stage

The following example use `SDEV` :

```bash
curl --request POST \
  --url https://<host>/api/admin/projects/plan/artifact/1/validate \
  --header 'Authorization: Bearer <JWT_TOKEN>' \
```

## Conclusion

With this last protocol, the published artifact of the project (might) ha.s.ve 
been deployed to Terraform