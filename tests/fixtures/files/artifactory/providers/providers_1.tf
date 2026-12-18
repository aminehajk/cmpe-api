terraform {
    required_providers {
        vra = {
            source  = "pathtotfe.cm-cic.fr/ei-cloud/vra",
            version = "~> 0.7.3"
        }
        random = {
            source  = "pathtotfe.cm-cic.fr/ei-cloud/random"
            version = "~> 3.5.1"
        }
    }
}

provider "vra" {  
    insecure = false
}