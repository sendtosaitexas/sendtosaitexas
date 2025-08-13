#!/bin/bash

# X12 837 to FHIR Azure Function Deployment Script
# This script helps deploy the function to Azure

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
RESOURCE_GROUP=""
FUNCTION_APP_NAME=""
STORAGE_ACCOUNT=""
LOCATION="eastus"
PYTHON_VERSION="3.9"

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to validate configuration
validate_config() {
    if [ -z "$RESOURCE_GROUP" ] || [ -z "$FUNCTION_APP_NAME" ] || [ -z "$STORAGE_ACCOUNT" ]; then
        print_error "Missing required configuration. Please set:"
        echo "  - RESOURCE_GROUP"
        echo "  - FUNCTION_APP_NAME"
        echo "  - STORAGE_ACCOUNT"
        echo ""
        echo "Edit this script and set the variables at the top."
        exit 1
    fi
}

# Function to check prerequisites
check_prerequisites() {
    print_status "Checking prerequisites..."
    
    if ! command_exists "az"; then
        print_error "Azure CLI not found. Please install Azure CLI first."
        echo "  https://docs.microsoft.com/en-us/cli/azure/install-azure-cli"
        exit 1
    fi
    
    if ! command_exists "func"; then
        print_error "Azure Functions Core Tools not found. Please install Azure Functions Core Tools first."
        echo "  npm install -g azure-functions-core-tools@4 --unsafe-perm true"
        exit 1
    fi
    
    print_success "Prerequisites check passed"
}

# Function to login to Azure
azure_login() {
    print_status "Checking Azure login status..."
    
    if ! az account show >/dev/null 2>&1; then
        print_status "Not logged in to Azure. Starting login process..."
        az login
    else
        print_success "Already logged in to Azure"
    fi
}

# Function to create resource group
create_resource_group() {
    print_status "Creating resource group '$RESOURCE_GROUP'..."
    
    if az group show --name "$RESOURCE_GROUP" >/dev/null 2>&1; then
        print_warning "Resource group '$RESOURCE_GROUP' already exists"
    else
        az group create --name "$RESOURCE_GROUP" --location "$LOCATION"
        print_success "Resource group '$RESOURCE_GROUP' created"
    fi
}

# Function to create storage account
create_storage_account() {
    print_status "Creating storage account '$STORAGE_ACCOUNT'..."
    
    if az storage account show --name "$STORAGE_ACCOUNT" --resource-group "$RESOURCE_GROUP" >/dev/null 2>&1; then
        print_warning "Storage account '$STORAGE_ACCOUNT' already exists"
    else
        az storage account create \
            --name "$STORAGE_ACCOUNT" \
            --location "$LOCATION" \
            --resource-group "$RESOURCE_GROUP" \
            --sku "Standard_LRS"
        print_success "Storage account '$STORAGE_ACCOUNT' created"
    fi
}

# Function to create function app
create_function_app() {
    print_status "Creating function app '$FUNCTION_APP_NAME'..."
    
    if az functionapp show --name "$FUNCTION_APP_NAME" --resource-group "$RESOURCE_GROUP" >/dev/null 2>&1; then
        print_warning "Function app '$FUNCTION_APP_NAME' already exists"
    else
        az functionapp create \
            --resource-group "$RESOURCE_GROUP" \
            --consumption-plan-location "$LOCATION" \
            --runtime python \
            --runtime-version "$PYTHON_VERSION" \
            --functions-version 4 \
            --name "$FUNCTION_APP_NAME" \
            --storage-account "$STORAGE_ACCOUNT"
        print_success "Function app '$FUNCTION_APP_NAME' created"
    fi
}

# Function to configure function app settings
configure_function_app() {
    print_status "Configuring function app settings..."
    
    az functionapp config appsettings set \
        --name "$FUNCTION_APP_NAME" \
        --resource-group "$RESOURCE_GROUP" \
        --settings \
            "FUNCTIONS_WORKER_RUNTIME=python" \
            "PYTHON_THREADPOOL_THREAD_COUNT=1"
    
    print_success "Function app settings configured"
}

# Function to deploy the function
deploy_function() {
    print_status "Deploying function code..."
    
    # Build and deploy
    func azure functionapp publish "$FUNCTION_APP_NAME" --python
    
    print_success "Function deployed successfully"
}

# Function to show deployment info
show_deployment_info() {
    print_success "Deployment completed!"
    echo ""
    echo "Function App Details:"
    echo "  Name: $FUNCTION_APP_NAME"
    echo "  Resource Group: $RESOURCE_GROUP"
    echo "  Location: $LOCATION"
    echo ""
    
    # Get function app URL
    FUNCTION_URL=$(az functionapp show --name "$FUNCTION_APP_NAME" --resource-group "$RESOURCE_GROUP" --query "defaultHostName" -o tsv)
    
    echo "Endpoints:"
    echo "  Health Check: https://$FUNCTION_URL/api/health"
    echo "  X12 to FHIR: https://$FUNCTION_URL/api/x12-to-fhir"
    echo ""
    
    # Get function keys
    print_status "Getting function keys..."
    sleep 10  # Wait for deployment to complete
    
    if FUNCTION_KEY=$(az functionapp keys list --name "$FUNCTION_APP_NAME" --resource-group "$RESOURCE_GROUP" --query "functionKeys.default" -o tsv 2>/dev/null); then
        echo "Function Key: $FUNCTION_KEY"
        echo ""
        echo "Test with curl:"
        echo "  curl -X GET \"https://$FUNCTION_URL/api/health\""
        echo "  curl -X POST \"https://$FUNCTION_URL/api/x12-to-fhir?code=$FUNCTION_KEY\" \\"
        echo "       -H \"Content-Type: application/json\" \\"
        echo "       -d @examples/sample_request.json"
    else
        print_warning "Could not retrieve function keys. You can get them from the Azure portal."
    fi
}

# Main deployment function
deploy() {
    echo "🚀 X12 837 to FHIR Azure Function Deployment"
    echo "============================================="
    echo ""
    
    validate_config
    check_prerequisites
    azure_login
    create_resource_group
    create_storage_account
    create_function_app
    configure_function_app
    deploy_function
    show_deployment_info
}

# Help function
show_help() {
    echo "X12 837 to FHIR Azure Function Deployment Script"
    echo ""
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  deploy    Deploy the function to Azure (default)"
    echo "  help      Show this help message"
    echo ""
    echo "Before running, edit this script and set:"
    echo "  - RESOURCE_GROUP: Azure resource group name"
    echo "  - FUNCTION_APP_NAME: Azure function app name (must be globally unique)"
    echo "  - STORAGE_ACCOUNT: Azure storage account name (must be globally unique)"
    echo ""
    echo "Example configuration:"
    echo "  RESOURCE_GROUP=\"x12-fhir-rg\""
    echo "  FUNCTION_APP_NAME=\"my-x12-fhir-func-\$(date +%s)\""
    echo "  STORAGE_ACCOUNT=\"x12fhirstorage\$(date +%s)\""
}

# Main script logic
case "${1:-deploy}" in
    "deploy")
        deploy
        ;;
    "help")
        show_help
        ;;
    *)
        print_error "Unknown command: $1"
        show_help
        exit 1
        ;;
esac