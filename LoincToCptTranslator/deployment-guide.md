# Azure Function Deployment Guide

## Prerequisites

1. **Azure Account**: Ensure you have an active Azure subscription
2. **Azure CLI**: Install Azure CLI on your development machine
3. **Azure Functions Core Tools**: Already installed (v4)
4. **Resource Group**: Create or use existing resource group

## Step 1: Azure Login

```bash
az login
```

## Step 2: Create Resource Group (if needed)

```bash
az group create --name "rg-loinc-cpt-translator" --location "East US"
```

## Step 3: Create Storage Account

```bash
az storage account create \
  --name "saloincstg$(date +%s)" \
  --location "East US" \
  --resource-group "rg-loinc-cpt-translator" \
  --sku "Standard_LRS"
```

## Step 4: Create Function App

```bash
az functionapp create \
  --resource-group "rg-loinc-cpt-translator" \
  --consumption-plan-location "East US" \
  --runtime "dotnet" \
  --runtime-version "8" \
  --functions-version "4" \
  --name "func-loinc-cpt-translator-$(date +%s)" \
  --storage-account "saloincstg$(date +%s)"
```

## Step 5: Deploy Function

```bash
# From the project directory
func azure functionapp publish <YourFunctionAppName>
```

## Step 6: Configure Application Settings (Optional)

```bash
az functionapp config appsettings set \
  --name "<YourFunctionAppName>" \
  --resource-group "rg-loinc-cpt-translator" \
  --settings "ENVIRONMENT=production"
```

## Step 7: Configure CORS (if needed for web applications)

```bash
az functionapp cors add \
  --name "<YourFunctionAppName>" \
  --resource-group "rg-loinc-cpt-translator" \
  --allowed-origins "*"
```

## Step 8: Test Deployment

After deployment, test your endpoints:

```bash
# Replace with your actual function app URL
FUNCTION_URL="https://<YourFunctionAppName>.azurewebsites.net"

# Test health check
curl "$FUNCTION_URL/api/health"

# Test translation (you'll need a function key)
curl -X POST "$FUNCTION_URL/api/translate?code=<FunctionKey>" \
  -H "Content-Type: application/json" \
  -d '{"loincCode": "718-7", "includeDetails": true}'
```

## Function Keys

After deployment, get your function keys:

```bash
az functionapp function keys list \
  --name "<YourFunctionAppName>" \
  --resource-group "rg-loinc-cpt-translator" \
  --function-name "TranslateLoinctoCpt"
```

## Monitoring and Logging

### Enable Application Insights

```bash
az monitor app-insights component create \
  --app "ai-loinc-cpt-translator" \
  --location "East US" \
  --resource-group "rg-loinc-cpt-translator"
```

### Link to Function App

```bash
az functionapp config appsettings set \
  --name "<YourFunctionAppName>" \
  --resource-group "rg-loinc-cpt-translator" \
  --settings "APPINSIGHTS_INSTRUMENTATIONKEY=<InstrumentationKey>"
```

## Security Configuration

### Disable Anonymous Access (Production)

Update your function attributes to use `AuthorizationLevel.Function` or higher:

```csharp
[HttpTrigger(AuthorizationLevel.Function, "get", "post", Route = "translate")]
```

### Environment Variables

Store sensitive configuration in Azure Key Vault or App Settings:

```bash
az functionapp config appsettings set \
  --name "<YourFunctionAppName>" \
  --resource-group "rg-loinc-cpt-translator" \
  --settings "DATABASE_CONNECTION=<YourConnectionString>"
```

## Scaling Configuration

### Premium Plan (for production workloads)

```bash
az functionapp plan create \
  --resource-group "rg-loinc-cpt-translator" \
  --name "plan-loinc-cpt-premium" \
  --location "East US" \
  --sku "EP1"

az functionapp update \
  --name "<YourFunctionAppName>" \
  --resource-group "rg-loinc-cpt-translator" \
  --plan "plan-loinc-cpt-premium"
```

## Database Integration (Optional)

If extending to use a database instead of in-memory data:

### Azure SQL Database

```bash
az sql server create \
  --name "sql-loinc-cpt-server" \
  --resource-group "rg-loinc-cpt-translator" \
  --location "East US" \
  --admin-user "sqladmin" \
  --admin-password "<SecurePassword>"

az sql db create \
  --resource-group "rg-loinc-cpt-translator" \
  --server "sql-loinc-cpt-server" \
  --name "LoincCptDatabase" \
  --edition "Basic"
```

### Cosmos DB

```bash
az cosmosdb create \
  --name "cosmos-loinc-cpt" \
  --resource-group "rg-loinc-cpt-translator" \
  --kind "GlobalDocumentDB"
```

## CI/CD with GitHub Actions

Create `.github/workflows/azure-functions.yml`:

```yaml
name: Deploy Azure Function

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    
    - name: Setup .NET
      uses: actions/setup-dotnet@v1
      with:
        dotnet-version: '8.0.x'
    
    - name: Build
      run: dotnet build --configuration Release
    
    - name: Deploy to Azure Functions
      uses: Azure/functions-action@v1
      with:
        app-name: ${{ secrets.AZURE_FUNCTIONAPP_NAME }}
        package: './LoincToCptTranslator'
        publish-profile: ${{ secrets.AZURE_FUNCTIONAPP_PUBLISH_PROFILE }}
```

## Troubleshooting

### Common Issues

1. **Function not starting**: Check Application Insights for startup errors
2. **Dependency injection errors**: Verify Startup.cs configuration
3. **Memory issues**: Consider upgrading to Premium plan
4. **Cold start delays**: Use Premium plan or configure always-on

### Debugging

```bash
# View logs
az functionapp log tail --name "<YourFunctionAppName>" --resource-group "rg-loinc-cpt-translator"

# Check configuration
az functionapp config show --name "<YourFunctionAppName>" --resource-group "rg-loinc-cpt-translator"
```

## Cost Optimization

1. Use Consumption plan for development/testing
2. Implement caching to reduce execution time
3. Monitor with Application Insights to identify optimization opportunities
4. Use slot deployments for staging/production separation

## Backup and Recovery

```bash
# Export ARM template for infrastructure as code
az group export --name "rg-loinc-cpt-translator" > deployment-template.json
```

This deployment guide provides a comprehensive approach to deploying your LOINC to CPT Translator Azure Function to production.