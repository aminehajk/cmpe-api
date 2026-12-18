variable w2k22-1-region{ 
  type = string 
} 
 
variable w2k22-1-stage{ 
  type = string 
} 
 
 
variable w2k22-1-deployment_description { 
  type        = string 
  description = "Deployment description to be used in vRA deployment." 
} 
 
variable w2k22-1-project { 
  type        = string 
  description = "vRealize project name. Example:  'r-vano '" 
} 
 
variable w2k22-1-environment { 
  type        = string 
  description = "Environement to deploy the vm" 
  default     = "default" 
} 
 
variable w2k22-1-appteam { 
  type        = string 
  description = "Specify the team responsible for the application part. Example:  'PTEC3P10@e-i.com '" 
} 
 
variable w2k22-1-vmdesc { 
  type        = string 
  description = "Virtual machine description will be used in WKIT/RTOS cards" 
} 
 
variable w2k22-1-suffix { 
  type        = string 
  description = "The free field is 10-chars long and is used in the VM name." 
} 
 
variable w2k22-1-flavor { 
  type        = string 
  description = "Flavor sizing" 
} 
 
variable w2k22-1-sla { 
  type        = string 
  description = "SLA level (please refer to flavor docs)" 
} 
 
variable w2k22-1-wsus_group { 
  type        = string 
  description = "This will plan update installations on the specified week, day and hour. (please refer to WSUS docs)" 
} 
 
variable w2k22-1-disks { 
  type = list(object({ 
    label = string 
    size = number 
    datastore = string 
  })) 
  default = [] 
} 
 
variable w2k22-1-bem { 
  type = string 
  description = "Bem selection for the vm" 
  default = "bem production" 
}