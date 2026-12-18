module "rhel8-1" {
  count                  = var.rhel8-1-count
  source                 = "s0dev00-tfes01.cloud.cm-cic.fr/ei-cloud/cris-tf-mod-rhel8/vra"
  version                = "1.0.1"
  project                = var.rhel8-1-project
  environment            = var.rhel8-1-environment
  deployment_description = var.rhel8-1-deployment_description
  deployment_name        = var.rhel8-1-deployment_name
  suffix                 = var.rhel8-1-suffix
  flavor		         = var.rhel8-1-flavor
  bem                    = var.rhel8-1-bem
  sla                    = var.rhel8-1-sla
  bigfix                 = var.rhel8-1-bigfix
  vmdesc                 = var.rhel8-1-vmdesc
  requested_for          = var.rhel8-1-requested_for
  tags                   = var.rhel8-1-tags
  disks                  = var.rhel8-1-disks
}