# LOINC to CPT Translator Azure Function

A serverless Azure Function application built in C# that provides translation services between LOINC (Logical Observation Identifiers Names and Codes) and CPT (Current Procedural Terminology) codes.

## Features

- **LOINC to CPT Translation**: Convert LOINC codes to their corresponding CPT codes
- **Confidence Scoring**: Each mapping includes a confidence score (0.0 to 1.0)
- **Multiple Mapping Types**: Support for Direct, Approximate, and Conditional mappings
- **Detailed Information**: Optional inclusion of full LOINC and CPT code details
- **Alternative Mappings**: Option to retrieve multiple CPT codes for a single LOINC code
- **RESTful API**: Clean HTTP endpoints with comprehensive error handling
- **Health Check**: Service health monitoring endpoint

## API Endpoints

### 1. Translate LOINC to CPT
**Endpoint**: `POST /api/translate` or `GET /api/translate`

#### POST Request Example:
```json
{
  "loincCode": "718-7",
  "includeDetails": true,
  "includeAlternatives": true,
  "minConfidenceScore": 0.8
}
```

#### GET Request Example:
```
GET /api/translate?loincCode=718-7&includeDetails=true&includeAlternatives=true&minConfidenceScore=0.8
```

#### Response Example:
```json
{
  "loincCode": "718-7",
  "loincDetails": {
    "code": "718-7",
    "longName": "Hemoglobin [Mass/volume] in Blood",
    "shortName": "Hemoglobin",
    "component": "Hemoglobin",
    "property": "MCnc",
    "timeAspect": "Pt",
    "system": "Bld",
    "scaleType": "Qn",
    "methodType": "",
    "status": "ACTIVE"
  },
  "results": [
    {
      "cptCode": "85027",
      "cptDetails": {
        "code": "85027",
        "description": "Blood count; complete (CBC), automated (Hgb, Hct, RBC, WBC and platelet count) and automated differential WBC count",
        "category": "Pathology and Laboratory",
        "section": "Hematology and Coagulation Procedures",
        "subSection": "Blood Count",
        "rvu": 0.23,
        "status": "Active",
        "effectiveDate": "2021-01-01T00:00:00",
        "expirationDate": null
      },
      "mappingType": "Direct",
      "confidenceScore": 0.95,
      "notes": "Hemoglobin is included in complete blood count"
    }
  ],
  "success": true,
  "errorMessage": null,
  "processedAt": "2025-01-01T15:30:00.000Z"
}
```

### 2. Get LOINC Details
**Endpoint**: `GET /api/loinc/{code}`

#### Example:
```
GET /api/loinc/718-7
```

#### Response:
```json
{
  "code": "718-7",
  "longName": "Hemoglobin [Mass/volume] in Blood",
  "shortName": "Hemoglobin",
  "component": "Hemoglobin",
  "property": "MCnc",
  "timeAspect": "Pt",
  "system": "Bld",
  "scaleType": "Qn",
  "methodType": "",
  "status": "ACTIVE"
}
```

### 3. Get CPT Details
**Endpoint**: `GET /api/cpt/{code}`

#### Example:
```
GET /api/cpt/85027
```

#### Response:
```json
{
  "code": "85027",
  "description": "Blood count; complete (CBC), automated (Hgb, Hct, RBC, WBC and platelet count) and automated differential WBC count",
  "category": "Pathology and Laboratory",
  "section": "Hematology and Coagulation Procedures",
  "subSection": "Blood Count",
  "rvu": 0.23,
  "status": "Active",
  "effectiveDate": "2021-01-01T00:00:00",
  "expirationDate": null
}
```

### 4. Health Check
**Endpoint**: `GET /api/health`

#### Response:
```json
{
  "status": "healthy",
  "timestamp": "2025-01-01T15:30:00.000Z",
  "version": "1.0.0",
  "service": "LOINC to CPT Translator"
}
```

## Sample Data

The application includes sample mappings for the following LOINC codes:

| LOINC Code | Description | CPT Mappings |
|------------|-------------|--------------|
| 718-7 | Hemoglobin [Mass/volume] in Blood | 85027, 85025 |
| 4544-3 | Hematocrit [Volume Fraction] of Blood | 85027, 85025 |
| 2093-3 | Cholesterol [Mass/volume] in Serum or Plasma | 80061, 83718 |
| 33747-0 | Anesthesia physical status modifier | 00100 |

## Mapping Types

- **Direct**: Exact or near-exact mapping between LOINC and CPT codes
- **Approximate**: Close mapping but may not be exact match
- **Conditional**: Mapping that depends on specific clinical context

## Confidence Scores

- **0.9-1.0**: High confidence mapping
- **0.7-0.89**: Medium confidence mapping
- **0.5-0.69**: Low confidence mapping
- **Below 0.5**: Very low confidence, may require manual review

## Development Setup

### Prerequisites
- .NET 8.0 SDK
- Azure Functions Core Tools v4
- Visual Studio Code or Visual Studio

### Local Development
1. Clone the repository
2. Navigate to the project directory
3. Restore dependencies:
   ```bash
   dotnet restore
   ```
4. Run the function locally:
   ```bash
   func start
   ```

### Testing
Use tools like Postman, curl, or any HTTP client to test the endpoints:

```bash
# Test translation
curl -X POST http://localhost:7071/api/translate \
  -H "Content-Type: application/json" \
  -d '{"loincCode": "718-7", "includeDetails": true}'

# Test health check
curl http://localhost:7071/api/health
```

## Deployment

### Azure Function App Deployment
1. Create an Azure Function App in the Azure Portal
2. Deploy using Azure Functions Core Tools:
   ```bash
   func azure functionapp publish <FunctionAppName>
   ```

### Configuration
- Set appropriate authentication levels for production
- Configure CORS settings if needed for web applications
- Set up monitoring and logging through Application Insights

## Architecture

- **Models**: Data transfer objects for LOINC, CPT, and translation requests/responses
- **Services**: Business logic for translation and data retrieval
- **Data**: Repository pattern with in-memory data storage (can be extended to use databases)
- **Functions**: HTTP-triggered Azure Functions with dependency injection

## Extensibility

The application is designed for easy extension:

- **Database Integration**: Replace `InMemoryDataRepository` with SQL Server, Cosmos DB, or other data sources
- **External APIs**: Integrate with official LOINC and CPT databases
- **Caching**: Add Redis or other caching mechanisms for better performance
- **Authentication**: Implement OAuth, API keys, or other authentication mechanisms
- **Validation**: Add more sophisticated validation rules
- **Analytics**: Add usage tracking and analytics

## Error Handling

The API returns appropriate HTTP status codes:
- **200 OK**: Successful translation
- **400 Bad Request**: Invalid input parameters
- **404 Not Found**: LOINC code not found or no mappings available
- **500 Internal Server Error**: Unexpected server errors

## Security Considerations

- Function-level authentication is enabled by default
- Input validation prevents injection attacks
- Sensitive data should be stored in Azure Key Vault in production
- Consider implementing rate limiting for production use

## License

This project is provided as a sample implementation. Please ensure compliance with LOINC and CPT licensing requirements for production use.