variable region{
  type = string 
} 
 
variable stage{ 
  type = string 
} 
 
 
variable deployment_description { 
  type        = string 
  description = "Deployment description to be used in vRA deployment." 
} 
 
variable project { 
  type        = string 
  description = "vRealize project name. Example:  'r-vano '" 
} 
 
variable environment { 
  type        = string 
  description = "Environement to deploy the vm" 
  default     = "default" 
} 
 
variable appteam { 
  type        = string 
  description = "Specify the team responsible for the application part. Example:  'PTEC3P10@e-i.com '" 
} 
 
variable vmdesc { 
  type        = string 
  description = "Virtual machine description will be used in WKIT/RTOS cards" 
} 
 
variable suffix { 
  type        = string 
  description = "The free field is 10-chars long and is used in the VM name." 
} 
 
variable flavor { 
  type        = string 
  description = "Flavor sizing" 
} 
 
variable sla { 
  type        = string 
  description = "SLA level (please refer to flavor docs)" 
} 
 
variable wsus_group { 
  type        = string 
  description = "This will plan update installations on the specified week, day and hour. (please refer to WSUS docs)" 
} 
 
variable disks { 
  type = list(object({ 
    label = string 
    size = number 
    datastore = string 
  })) 
  default = [] 
} 
 
variable bem { 
  type = string 
  description = "Bem selection for the vm" 
  default = "bem production" 
}
