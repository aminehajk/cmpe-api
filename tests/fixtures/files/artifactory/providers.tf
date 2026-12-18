terraform {
  required_providers {
    random = {
      source  = "localterraform.com/ei-cloud/random"
      version = "3.5.1"
    }
    vra = {
      source  = "localterraform.com/ei-cloud/vra",
      version = "0.7.3"
    }
  }
}

provider "vra" {
  insecure      = false
}