from config import get_provider_configs
from file_utils import create_structure, create_project_directory

def generate_terraform_structure(project_name, provider):
    """Generate Terraform boilerplate structure for the specified provider."""
    # Get provider configurations
    provider_configs = get_provider_configs(project_name)
    
    # Validate provider
    if provider.lower() not in provider_configs:
        raise ValueError(f"Provider '{provider}' is not supported. Choose from: {', '.join(provider_configs.keys())}")

    config = provider_configs[provider.lower()]

    # Define environment-specific variables.tf content
    env_variables_tf = {
        "aws": """
# Environment-specific variables
variable "aws_region" {
  description = "AWS region for deployment"
  type        = string
}

variable "project_name" {
  description = "Project name"
  type        = string
}

variable "subnet_cidr" {
  description = "CIDR block for the subnet"
  type        = string
}
""",
        "azure": """
# Environment-specific variables
variable "azure_region" {
  description = "Azure region for deployment"
  type        = string
}

variable "project_name" {
  description = "Project name"
  type        = string
}

variable "vnet_cidr" {
  description = "CIDR block for the VNet"
  type        = string
}
""",
        "gcp": """
# Environment-specific variables
variable "gcp_region" {
  description = "GCP region for deployment"
  type        = string
}

variable "gcp_project" {
  description = "GCP project ID"
  type        = string
}

variable "project_name" {
  description = "Project name"
  type        = string
}

variable "subnet_cidr" {
  description = "CIDR block for the subnet"
  type        = string
}
"""
    }

    # Define folder and file structure
    structure = {
        project_name: {
            "main.tf": config["main.tf"],
            "variables.tf": config["variables.tf"],
            "outputs.tf": """
# Terraform outputs
output "%s_id" {
  description = "ID of the main resource"
  value       = %s
}
""" % ("resource_group" if provider.lower() == "azure" else "vpc",
       "azurerm_resource_group.main.name" if provider.lower() == "azure" else
       "google_compute_network.main.name" if provider.lower() == "gcp" else "aws_vpc.main.id"),
            "provider.tf": config["provider.tf"],
            "modules": {
                "network": {
                    "main.tf": config["network_main.tf"],
                    "variables.tf": """
# Network module variables
%s
variable "project_name" {
  description = "Project name"
  type        = string
}
""" % (
    """
variable "vpc_id" {
  description = "VPC ID"
  type        = string
}

variable "subnet_cidr" {
  description = "CIDR block for the subnet"
  type        = string
  default     = "10.0.1.0/24"
}
""" if provider.lower() == "aws" else
    """
variable "resource_group_name" {
  description = "Resource group name"
  type        = string
}

variable "vnet_cidr" {
  description = "CIDR block for the VNet"
  type        = string
  default     = "10.0.0.0/16"
}

variable "azure_region" {
  description = "Azure region"
  type        = string
}
""" if provider.lower() == "azure" else
    """
variable "network_name" {
  description = "Network name"
  type        = string
}

variable "subnet_cidr" {
  description = "CIDR block for the subnet"
  type        = string
  default     = "10.0.1.0/24"
}

variable "gcp_region" {
  description = "GCP region"
  type        = string
}
"""),
                    "outputs.tf": """
# Network module outputs
output "subnet_id" {
  description = "ID of the created subnet"
  value       = %s
}
""" % ("azurerm_virtual_network.main.name" if provider.lower() == "azure" else
       "google_compute_subnetwork.main.name" if provider.lower() == "gcp" else "aws_subnet.main.id")
                }
            },
            "environments": {
                "dev": {
                    "main.tf": """
# Development environment configuration
module "network" {
  source        = "../../modules/network"
  %s
  project_name  = var.project_name
}
""" % (
    """
  vpc_id        = aws_vpc.main.id
  subnet_cidr   = var.subnet_cidr
""" if provider.lower() == "aws" else
    """
  resource_group_name = azurerm_resource_group.main.name
  vnet_cidr         = var.vnet_cidr
  azure_region      = var.azure_region
""" if provider.lower() == "azure" else
    """
  network_name  = google_compute_network.main.name
  subnet_cidr   = var.subnet_cidr
  gcp_region    = var.gcp_region
"""),
                    "variables.tf": env_variables_tf[provider.lower()],
                    "terraform.tfvars": config["dev_tfvars"]
                },
                "prod": {
                    "main.tf": """
# Production environment configuration
module "network" {
  source        = "../../modules/network"
  %s
  project_name  = var.project_name
}
""" % (
    """
  vpc_id        = aws_vpc.main.id
  subnet_cidr   = var.subnet_cidr
""" if provider.lower() == "aws" else
    """
  resource_group_name = azurerm_resource_group.main.name
  vnet_cidr         = var.vnet_cidr
  azure_region      = var.azure_region
""" if provider.lower() == "azure" else
    """
  network_name  = google_compute_network.main.name
  subnet_cidr   = var.subnet_cidr
  gcp_region    = var.gcp_region
"""),
                    "variables.tf": env_variables_tf[provider.lower()],
                    "terraform.tfvars": config["prod_tfvars"]
                }
            }
        }
    }

    # Create project directory
    base_path = create_project_directory(project_name)
    
    # Generate the structure
    create_structure("", structure)
    print(f"Terraform structure successfully created for provider {provider} at: {base_path}")

if __name__ == "__main__":
    project_name = input("Enter the project name: ") or "my-terraform-project"
    provider = input("Enter the provider (aws, azure, gcp): ").lower() or "aws"
    generate_terraform_structure(project_name, provider)