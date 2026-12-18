terraform {
    required_providers {
        vra = {
            source  = "pathtotfe.cm-cic.fr/ei-cloud/vra",
            version = ">= 0.4"
        }
        random = {
            source  = "pathtotfe.cm-cic.fr/ei-cloud/random"
            version = "~> 3.3"
        }
    }
}

provider "vra" {
    insecure = false
}