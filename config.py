def get_provider_configs(project_name):
    """Return provider-specific configurations for Terraform files."""
    return {
        "aws": {
            "provider.tf": """
# AWS provider configuration
provider "aws" {
  region = var.aws_region
}
""",
            "main.tf": """
# Main Terraform configuration
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 4.0"
    }
  }
}

# Example AWS resource
resource "aws_vpc" "main" {
  cidr_block = var.vpc_cidr
  tags = {
    Name = "${var.project_name}-vpc"
  }
}
""",
            "variables.tf": """
# Variable definitions
variable "aws_region" {
  description = "AWS region for deployment"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Project name"
  type        = string
  default     = "%s"
}

variable "vpc_cidr" {
  description = "CIDR block for the VPC"
  type        = string
  default     = "10.0.0.0/16"
}
""" % project_name,
            "network_main.tf": """
# Network module
resource "aws_subnet" "main" {
  vpc_id     = var.vpc_id
  cidr_block = var.subnet_cidr
  tags = {
    Name = "${var.project_name}-subnet"
  }
}
""",
            "dev_tfvars": """
aws_region   = "us-east-1"
project_name = "%s"
subnet_cidr  = "10.0.1.0/24"
""" % project_name,
            "prod_tfvars": """
aws_region   = "us-east-1"
project_name = "%s"
subnet_cidr  = "10.0.2.0/24"
""" % project_name
        },
        "azure": {
            "provider.tf": """
# Azure provider configuration
provider "azurerm" {
  features {}
}
""",
            "main.tf": """
# Main Terraform configuration
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
  }
}

# Example Azure resource
resource "azurerm_resource_group" "main" {
  name     = "${var.project_name}-rg"
  location = var.azure_region
}
""",
            "variables.tf": """
# Variable definitions
variable "azure_region" {
  description = "Azure region for deployment"
  type        = string
  default     = "East US"
}

variable "project_name" {
  description = "Project name"
  type        = string
  default     = "%s"
}
""" % project_name,
            "network_main.tf": """
# Network module
resource "azurerm_virtual_network" "main" {
  name                = "${var.project_name}-vnet"
  address_space       = [var.vnet_cidr]
  location            = var.azure_region
  resource_group_name = var.resource_group_name
}
""",
            "dev_tfvars": """
azure_region = "East US"
project_name = "%s"
vnet_cidr    = "10.0.0.0/16"
""" % project_name,
            "prod_tfvars": """
azure_region = "East US"
project_name = "%s"
vnet_cidr    = "10.0.0.0/16"
""" % project_name
        },
        "gcp": {
            "provider.tf": """
# GCP provider configuration
provider "google" {
  project = var.gcp_project
  region  = var.gcp_region
}
""",
            "main.tf": """
# Main Terraform configuration
terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 4.0"
    }
  }
}

# Example GCP resource
resource "google_compute_network" "main" {
  name                    = "${var.project_name}-vpc"
  auto_create_subnetworks = false
}
""",
            "variables.tf": """
# Variable definitions
variable "gcp_region" {
  description = "GCP region for deployment"
  type        = string
  default     = "us-central1"
}

variable "gcp_project" {
  description = "GCP project ID"
  type        = string
  default     = "my-project"
}

variable "project_name" {
  description = "Project name"
  type        = string
  default     = "%s"
}
""" % project_name,
            "network_main.tf": """
# Network module
resource "google_compute_subnetwork" "main" {
  name          = "${var.project_name}-subnet"
  ip_cidr_range = var.subnet_cidr
  network       = var.network_name
  region        = var.gcp_region
}
""",
            "dev_tfvars": """
gcp_region   = "us-central1"
gcp_project  = "my-project"
project_name = "%s"
subnet_cidr  = "10.0.1.0/24"
""" % project_name,
            "prod_tfvars": """
gcp_region   = "us-central1"
gcp_project  = "my-project"
project_name = "%s"
subnet_cidr  = "10.0.2.0/24"
""" % project_name
        }
    }