variable rhel8-1-count{
  type = string
}

variable rhel8-1-region{
  type = string
}

variable rhel8-1-stage{
  type = string
}

variable rhel8-1-project{
  type        = string
  description = "VRA project in which the deployment will be created"
}

variable rhel8-1-environment {
  type        = string
  description = "Environement to deploy the vm"
  default     = "default"
    validation {
    condition     = contains(["default"], var.rhel8-1-environment)
    error_message = "Environment allowed value are 'default'."
  }
}

variable rhel8-1-deployment_description{
  type        = string
  description = "Deployment description in VRA"
}

variable rhel8-1-deployment_name{
  type        = string
  description = "Deployment description in VRA"
}

variable rhel8-1-suffix {
  type            = string
  description     = "The free field is 10-chars long and is used in the VM name."
  validation {
    condition     = can(regex("[0-9a-zA-Z]{10}", var.rhel8-1-suffix))
    error_message = "The suffix value must be ten characters long."
  }
}

variable rhel8-1-flavor{
  type = string
}

variable rhel8-1-bem{
  type = string
}

variable rhel8-1-sla{
  type = string
}

variable rhel8-1-bigfix{
  type = string
}

variable rhel8-1-vmdesc{
  type = string
}

variable rhel8-1-requested_for{
  type = string
  description = "team owner of the deployment"
}

variable rhel8-1-disks {
  type = list(object({
    label     = string
    size      = number
    datastore = string
  }))
  default = []
}

variable rhel8-1-tags {
  type = list(object({
    key        = string
    value      = string
  }))
  default = []
}
