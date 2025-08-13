import azure.functions as func
import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime
import traceback

from x12_parser import X12_837_Parser
from fhir_builder import FHIRBundleBuilder

app = func.FunctionApp()

@app.route(route="x12-to-fhir", auth_level=func.AuthLevel.FUNCTION, methods=["POST"])
def x12_to_fhir_converter(req: func.HttpRequest) -> func.HttpResponse:
    """
    Azure Function to convert X12 837 Healthcare Claim to FHIR Bundle
    
    Expected POST body:
    {
        "x12_data": "ISA*00*          *00*          *ZZ*SUBMITTER      *ZZ*RECEIVER       *...",
        "transaction_id": "optional-unique-id"
    }
    
    Returns:
    {
        "status": "success|error",
        "fhir_bundle": {...},  // FHIR Bundle JSON
        "transaction_id": "...",
        "processed_at": "2024-01-01T12:00:00Z",
        "error": "error message if status is error"
    }
    """
    logging.info('X12 to FHIR conversion function triggered.')
    
    try:
        # Validate request method
        if req.method != 'POST':
            return func.HttpResponse(
                json.dumps({
                    "status": "error",
                    "error": "Only POST method is supported"
                }),
                status_code=405,
                headers={"Content-Type": "application/json"}
            )
        
        # Parse request body
        try:
            req_body = req.get_json()
            if not req_body:
                return func.HttpResponse(
                    json.dumps({
                        "status": "error",
                        "error": "Request body is required"
                    }),
                    status_code=400,
                    headers={"Content-Type": "application/json"}
                )
        except Exception as e:
            return func.HttpResponse(
                json.dumps({
                    "status": "error",
                    "error": f"Invalid JSON in request body: {str(e)}"
                }),
                status_code=400,
                headers={"Content-Type": "application/json"}
            )
        
        # Extract X12 data
        x12_data = req_body.get('x12_data')
        if not x12_data:
            return func.HttpResponse(
                json.dumps({
                    "status": "error",
                    "error": "x12_data field is required in request body"
                }),
                status_code=400,
                headers={"Content-Type": "application/json"}
            )
        
        transaction_id = req_body.get('transaction_id', f"tx_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}")
        
        logging.info(f'Processing X12 837 transaction: {transaction_id}')
        
        # Parse X12 837 data
        parser = X12_837_Parser()
        parsed_data = parser.parse(x12_data)
        
        # Build FHIR Bundle
        fhir_builder = FHIRBundleBuilder()
        fhir_bundle = fhir_builder.build_bundle(parsed_data, transaction_id)
        
        # Prepare response
        response_data = {
            "status": "success",
            "fhir_bundle": fhir_bundle,
            "transaction_id": transaction_id,
            "processed_at": datetime.utcnow().isoformat() + "Z"
        }
        
        logging.info(f'Successfully converted X12 837 to FHIR Bundle for transaction: {transaction_id}')
        
        return func.HttpResponse(
            json.dumps(response_data, indent=2),
            status_code=200,
            headers={"Content-Type": "application/json"}
        )
        
    except ValueError as ve:
        error_msg = f"Validation error: {str(ve)}"
        logging.error(error_msg)
        return func.HttpResponse(
            json.dumps({
                "status": "error",
                "error": error_msg,
                "transaction_id": req_body.get('transaction_id') if 'req_body' in locals() else None
            }),
            status_code=400,
            headers={"Content-Type": "application/json"}
        )
        
    except Exception as e:
        error_msg = f"Internal server error: {str(e)}"
        logging.error(f"{error_msg}\nTraceback: {traceback.format_exc()}")
        return func.HttpResponse(
            json.dumps({
                "status": "error",
                "error": error_msg,
                "transaction_id": req_body.get('transaction_id') if 'req_body' in locals() else None
            }),
            status_code=500,
            headers={"Content-Type": "application/json"}
        )


@app.route(route="health", auth_level=func.AuthLevel.ANONYMOUS, methods=["GET"])
def health_check(req: func.HttpRequest) -> func.HttpResponse:
    """Health check endpoint"""
    return func.HttpResponse(
        json.dumps({
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "service": "X12-837-to-FHIR-Converter"
        }),
        status_code=200,
        headers={"Content-Type": "application/json"}
    )