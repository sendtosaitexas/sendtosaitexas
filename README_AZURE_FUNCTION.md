# Azure Function - LOINC to CPT Code Translation

This Azure Function provides a REST API to translate LOINC (Logical Observation Identifiers Names and Codes) to CPT (Current Procedural Terminology) codes using Azure SQL Managed Instance.

## Features

- **HTTP REST API**: GET endpoint for LOINC to CPT translation
- **Azure SQL Integration**: Connects to Azure SQL Managed Instance
- **Stored Procedure Support**: Calls configurable stored procedure for translation
- **Error Handling**: Comprehensive error handling and logging
- **Health Check**: Built-in health check endpoint
- **Scalable**: Built on Azure Functions consumption plan

## API Endpoints

### 1. Translate LOINC to CPT
- **Endpoint**: `GET /api/translate-loinc`
- **Query Parameter**: `loinc_code` (required)
- **Example**: `GET /api/translate-loinc?loinc_code=1234-5`

**Response Format:**
```json
{
  "loinc_code": "1234-5",
  "cpt_code": "12345",
  "description": "Sample procedure description",
  "mapping_confidence": 0.95,
  "status": "success"
}
```

### 2. Health Check
- **Endpoint**: `GET /api/health`
- **Purpose**: Verify function and database connectivity

## Prerequisites

1. **Azure Account** with appropriate permissions
2. **Azure SQL Managed Instance** or Azure SQL Database
3. **Storage Account** for Azure Functions
4. **Python 3.9+** for local development

## Database Setup

### Required Stored Procedure

Create a stored procedure named `sp_TranslateLOINCToCPT` (or configure custom name) that:
- Takes a LOINC code as input parameter
- Returns CPT code, description, and confidence score
- See `sql/sample_stored_procedure.sql` for reference implementation

### Expected Database Schema

The function expects the stored procedure to return:
1. CPT Code (string)
2. Description (string) 
3. Mapping Confidence (decimal)

## Configuration

### Environment Variables

Update `local.settings.json` or Azure Function App settings:

```json
{
  "AZURE_SQL_CONNECTION_STRING": "Server=tcp:your-server.database.windows.net,1433;Database=your-database;User ID=your-username;Password=your-password;Encrypt=true;TrustServerCertificate=false;Connection Timeout=30;",
  "STORED_PROCEDURE_NAME": "sp_TranslateLOINCToCPT"
}
```

### Connection String Format

For Azure SQL Managed Instance:
```
Server=tcp:your-managed-instance.public.database.windows.net,3342;Database=your-database;User ID=your-username;Password=your-password;Encrypt=true;TrustServerCertificate=false;Connection Timeout=30;
```

## Local Development

### Setup

1. **Install Azure Functions Core Tools**:
   ```bash
   npm install -g azure-functions-core-tools@4 --unsafe-perm true
   ```

2. **Install Python Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Local Settings**:
   - Copy `local.settings.json` and update connection string
   - Ensure your IP is whitelisted on Azure SQL firewall

4. **Run Locally**:
   ```bash
   func start
   ```

### Testing

Test the function locally:
```bash
# Health check
curl http://localhost:7071/api/health

# Translation
curl "http://localhost:7071/api/translate-loinc?loinc_code=1234-5"
```

## Deployment

### Option 1: Azure CLI

```bash
# Create resource group
az group create --name myResourceGroup --location "East US"

# Create function app
az functionapp create \
  --resource-group myResourceGroup \
  --consumption-plan-location "East US" \
  --runtime python \
  --runtime-version 3.9 \
  --functions-version 4 \
  --name myLoincCptFunction \
  --storage-account mystorageaccount

# Deploy function
func azure functionapp publish myLoincCptFunction
```

### Option 2: ARM Template

Use the provided `deployment.json` ARM template:
```bash
az deployment group create \
  --resource-group myResourceGroup \
  --template-file deployment.json \
  --parameters functionAppName=myLoincCptFunction storageAccountName=mystorageaccount
```

### Option 3: Visual Studio Code

1. Install Azure Functions extension
2. Right-click on function folder → "Deploy to Function App"
3. Follow the wizard to create/select Azure resources

## Configuration in Azure

### Application Settings

Set these in the Azure portal under Function App → Configuration:

- `AZURE_SQL_CONNECTION_STRING`: Your Azure SQL connection string
- `STORED_PROCEDURE_NAME`: Name of your stored procedure (default: sp_TranslateLOINCToCPT)

### Network Security

- Configure Azure SQL firewall rules to allow Azure services
- Consider using Azure Private Endpoints for enhanced security
- Enable HTTPS only in Function App settings

## Monitoring and Logging

### Application Insights

The function includes Application Insights integration for:
- Request tracking
- Performance monitoring
- Error logging
- Custom telemetry

### Logs

Access logs via:
- Azure portal → Function App → Monitor
- Application Insights → Logs
- Log streaming in Azure portal

## Security Considerations

1. **Authentication**: Function uses `AuthLevel.FUNCTION` - requires function key
2. **Connection Strings**: Store in Azure Key Vault for production
3. **Network**: Use private endpoints and VNet integration
4. **HTTPS**: Always use HTTPS in production
5. **Firewall**: Configure SQL firewall rules appropriately

## Performance Optimization

1. **Connection Pooling**: Implemented via pyodbc connection management
2. **Timeout Settings**: Configured appropriate connection and function timeouts
3. **Scaling**: Consumption plan auto-scales based on demand
4. **Caching**: Consider implementing result caching for frequently requested codes

## Error Handling

The function handles various error scenarios:
- Missing or invalid LOINC codes (400 Bad Request)
- Database connection failures (500 Internal Server Error)
- No mapping found (404 Not Found)
- General exceptions (500 Internal Server Error)

## Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Verify connection string format
   - Check Azure SQL firewall rules
   - Ensure credentials are correct

2. **Stored Procedure Not Found**
   - Verify procedure name in `STORED_PROCEDURE_NAME` setting
   - Check if procedure exists in database
   - Verify user permissions

3. **Function Not Responding**
   - Check Application Insights for errors
   - Verify function app is running
   - Check resource quotas and limits

### Debug Locally

1. Enable detailed logging in `host.json`
2. Use Azure Functions Core Tools logs
3. Test database connection separately

## Contributing

1. Follow Python PEP 8 style guidelines
2. Add comprehensive error handling
3. Include unit tests for new features
4. Update documentation for changes

## License

[Specify your license here]