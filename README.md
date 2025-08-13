# X12 837 to FHIR Azure Function

An Azure Function that converts X12 837 Healthcare Claims to FHIR R4 Bundle format via REST API.

## Overview

This Azure Function provides a REST endpoint that accepts X12 837 Professional Healthcare Claims and converts them to FHIR R4 compliant Bundle resources. The function is designed to handle healthcare claim processing and interoperability between X12 EDI and FHIR standards.

## Features

- **REST API Endpoint**: Accepts POST requests with X12 837 data
- **X12 837 Parser**: Comprehensive parsing of X12 837 Professional Healthcare Claims
- **FHIR R4 Compliance**: Generates valid FHIR R4 Bundle resources
- **Error Handling**: Robust validation and error reporting
- **Health Check**: Built-in health monitoring endpoint
- **Logging**: Comprehensive logging for monitoring and debugging

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   HTTP POST     │───▶│  Azure Function  │───▶│  FHIR Bundle    │
│   X12 837 Data  │    │                  │    │  JSON Response  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │   X12 Parser     │
                    │   FHIR Builder   │
                    └──────────────────┘
```

## API Endpoints

### POST /api/x12-to-fhir

Converts X12 837 data to FHIR Bundle.

**Request Body:**
```json
{
  "x12_data": "ISA*00*          *00*          *ZZ*SUBMITTER      *ZZ*RECEIVER       *...",
  "transaction_id": "optional-unique-id"
}
```

**Response:**
```json
{
  "status": "success",
  "fhir_bundle": {
    "resourceType": "Bundle",
    "id": "...",
    "type": "collection",
    "entry": [...]
  },
  "transaction_id": "tx_20240101_120000",
  "processed_at": "2024-01-01T12:00:00Z"
}
```

**Error Response:**
```json
{
  "status": "error",
  "error": "Error description",
  "transaction_id": "tx_20240101_120000"
}
```

### GET /api/health

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00Z",
  "service": "X12-837-to-FHIR-Converter"
}
```

## FHIR Resources Generated

The function generates the following FHIR R4 resources:

1. **Bundle** - Container for all resources
2. **Organization** - Healthcare provider and submitter organizations
3. **Patient** - Patient/subscriber information
4. **Practitioner** - Individual healthcare providers (when applicable)
5. **Coverage** - Insurance coverage information
6. **Claim** - Healthcare claim with service lines

## X12 837 Segments Supported

| Segment | Description | FHIR Mapping |
|---------|-------------|--------------|
| ISA/IEA | Interchange Control | Bundle metadata |
| GS/GE | Functional Group | Bundle metadata |
| ST/SE | Transaction Set | Bundle metadata |
| NM1*41 | Submitter | Organization (submitter) |
| NM1*40 | Receiver | Organization (receiver) |
| NM1*85 | Billing Provider | Organization (provider) |
| NM1*IL | Subscriber | Patient, Coverage |
| NM1*QC | Patient | Patient |
| CLM | Claim Information | Claim |
| SV1 | Service Line | Claim.item |
| DTP | Date/Time | Various date fields |
| DMG | Demographics | Patient demographics |
| N3/N4 | Address | Address elements |
| PER | Contact | Contact information |

## Installation and Deployment

### Prerequisites

- Python 3.8+
- Azure Functions Core Tools
- Azure CLI

### Local Development

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd x12-837-to-fhir-function
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run locally:**
   ```bash
   func start
   ```

4. **Test the endpoint:**
   ```bash
   curl -X POST http://localhost:7071/api/x12-to-fhir \
     -H "Content-Type: application/json" \
     -d @examples/sample_request.json
   ```

### Azure Deployment

1. **Create Azure Function App:**
   ```bash
   az functionapp create \
     --resource-group myResourceGroup \
     --consumption-plan-location eastus \
     --runtime python \
     --runtime-version 3.8 \
     --functions-version 4 \
     --name myX12ToFhirFunction \
     --storage-account mystorageaccount
   ```

2. **Deploy the function:**
   ```bash
   func azure functionapp publish myX12ToFhirFunction
   ```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `AzureWebJobsStorage` | Storage connection string | Required |
| `FUNCTIONS_WORKER_RUNTIME` | Runtime environment | `python` |
| `PYTHON_THREADPOOL_THREAD_COUNT` | Thread pool size | `1` |

### Function Settings

- **Timeout**: 5 minutes (configurable in host.json)
- **Memory**: Scales based on consumption plan
- **Authentication**: Function key required for x12-to-fhir endpoint

## Error Handling

The function includes comprehensive error handling:

- **400 Bad Request**: Invalid input data or malformed X12
- **405 Method Not Allowed**: Non-POST requests to conversion endpoint
- **500 Internal Server Error**: Processing errors with detailed logging

## Monitoring and Logging

- **Application Insights**: Integrated for monitoring and analytics
- **Function Logs**: Detailed logging for debugging
- **Health Endpoint**: For monitoring service availability

## Security Considerations

- **Function Keys**: Required for API access
- **Input Validation**: Comprehensive validation of X12 data
- **Error Sanitization**: Sensitive data not exposed in error messages
- **HTTPS Only**: Enforced for all API calls

## Testing

### Sample X12 837 Data

```
ISA*00*          *00*          *ZZ*SUBMITTER      *ZZ*RECEIVER       *241201*1200*^*00501*000000001*0*P*:~
GS*HC*SUBMITTER*RECEIVER*20241201*1200*1*X*005010X222A1~
ST*837*0001*005010X222A1~
BHT*0019*00*1234567890*20241201*1200*CH~
NM1*41*2*SUBMITTER NAME*****46*SUBMITTERID~
NM1*40*2*RECEIVER NAME*****46*RECEIVERID~
HL*1**20*1~
NM1*85*1*PROVIDER*JOHN****XX*1234567890~
N3*123 MAIN ST~
N4*ANYTOWN*NY*12345~
HL*2*1*22*0~
SBR*P*18*GROUP123**CI***MC~
NM1*IL*1*DOE*JANE****MI*123456789~
DMG*D8*19800115*F~
NM1*PR*2*INSURANCE COMPANY*****PI*INSURANCEID~
CLM*CLAIM123*100***11:B:1*Y*A*Y*Y~
DTP*472*D8*20241201~
SV1*HC:99213*75*UN*1***1~
SE*18*0001~
GE*1*1~
IEA*1*000000001~
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
- Create an issue in the repository
- Contact: sendtosaitexas@gmail.com

## Changelog

### v1.0.0
- Initial release
- X12 837 parsing
- FHIR R4 Bundle generation
- REST API endpoints
- Comprehensive error handling
