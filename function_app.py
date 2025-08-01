import azure.functions as func
import logging
import json
import os
import pyodbc
from typing import Optional, Dict, Any

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)

class DatabaseManager:
    """Database connection and query manager for Azure SQL Managed Instance"""
    
    def __init__(self):
        self.connection_string = os.environ.get('AZURE_SQL_CONNECTION_STRING')
        self.stored_procedure_name = os.environ.get('STORED_PROCEDURE_NAME', 'sp_TranslateLOINCToCPT')
        
        if not self.connection_string:
            raise ValueError("AZURE_SQL_CONNECTION_STRING environment variable is not set")
    
    def get_connection(self) -> pyodbc.Connection:
        """Establish connection to Azure SQL Managed Instance"""
        try:
            # ODBC Driver for SQL Server
            driver = "{ODBC Driver 18 for SQL Server}"
            
            # Parse connection string and add driver if not present
            if "Driver=" not in self.connection_string:
                connection_string = f"Driver={driver};{self.connection_string}"
            else:
                connection_string = self.connection_string
            
            connection = pyodbc.connect(connection_string)
            logging.info("Successfully connected to Azure SQL Managed Instance")
            return connection
        except pyodbc.Error as e:
            logging.error(f"Database connection error: {str(e)}")
            raise
    
    def translate_loinc_to_cpt(self, loinc_code: str) -> Optional[Dict[str, Any]]:
        """
        Call stored procedure to translate LOINC code to CPT code
        
        Args:
            loinc_code (str): The LOINC code to translate
            
        Returns:
            Dict containing CPT code and related information, or None if not found
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Call the stored procedure
                cursor.execute(f"EXEC {self.stored_procedure_name} ?", loinc_code)
                
                # Fetch the result
                row = cursor.fetchone()
                
                if row:
                    # Assuming the stored procedure returns: CPT_Code, Description, Mapping_Confidence
                    # Adjust column names based on your actual stored procedure output
                    result = {
                        "loinc_code": loinc_code,
                        "cpt_code": row[0] if len(row) > 0 else None,
                        "description": row[1] if len(row) > 1 else None,
                        "mapping_confidence": row[2] if len(row) > 2 else None,
                        "status": "success"
                    }
                    logging.info(f"Successfully translated LOINC {loinc_code} to CPT {result['cpt_code']}")
                    return result
                else:
                    logging.warning(f"No CPT mapping found for LOINC code: {loinc_code}")
                    return {
                        "loinc_code": loinc_code,
                        "cpt_code": None,
                        "description": None,
                        "mapping_confidence": None,
                        "status": "not_found",
                        "message": "No CPT mapping found for the provided LOINC code"
                    }
                    
        except pyodbc.Error as e:
            logging.error(f"Database error during LOINC translation: {str(e)}")
            raise
        except Exception as e:
            logging.error(f"Unexpected error during LOINC translation: {str(e)}")
            raise

@app.route(route="translate-loinc", methods=["GET"])
def translate_loinc_to_cpt(req: func.HttpRequest) -> func.HttpResponse:
    """
    HTTP trigger function to translate LOINC code to CPT code
    
    Query Parameters:
        loinc_code (str): The LOINC code to translate (required)
    
    Returns:
        JSON response with CPT translation information
    """
    logging.info('LOINC to CPT translation function triggered.')
    
    try:
        # Get LOINC code from query parameters
        loinc_code = req.params.get('loinc_code')
        
        if not loinc_code:
            return func.HttpResponse(
                json.dumps({
                    "error": "Missing required parameter 'loinc_code'",
                    "status": "error",
                    "example": "/api/translate-loinc?loinc_code=1234-5"
                }),
                status_code=400,
                mimetype="application/json"
            )
        
        # Validate LOINC code format (basic validation)
        if not isinstance(loinc_code, str) or len(loinc_code.strip()) == 0:
            return func.HttpResponse(
                json.dumps({
                    "error": "Invalid LOINC code format",
                    "status": "error",
                    "provided_code": loinc_code
                }),
                status_code=400,
                mimetype="application/json"
            )
        
        loinc_code = loinc_code.strip()
        logging.info(f"Processing LOINC code: {loinc_code}")
        
        # Initialize database manager and perform translation
        db_manager = DatabaseManager()
        result = db_manager.translate_loinc_to_cpt(loinc_code)
        
        if result:
            status_code = 200 if result.get('status') == 'success' else 404
            return func.HttpResponse(
                json.dumps(result, indent=2),
                status_code=status_code,
                mimetype="application/json"
            )
        else:
            return func.HttpResponse(
                json.dumps({
                    "error": "Unexpected error during translation",
                    "status": "error",
                    "loinc_code": loinc_code
                }),
                status_code=500,
                mimetype="application/json"
            )
            
    except ValueError as ve:
        logging.error(f"Configuration error: {str(ve)}")
        return func.HttpResponse(
            json.dumps({
                "error": "Server configuration error",
                "status": "error",
                "message": "Database connection not properly configured"
            }),
            status_code=500,
            mimetype="application/json"
        )
        
    except pyodbc.Error as pe:
        logging.error(f"Database error: {str(pe)}")
        return func.HttpResponse(
            json.dumps({
                "error": "Database connection or query error",
                "status": "error",
                "message": "Unable to connect to database or execute query"
            }),
            status_code=500,
            mimetype="application/json"
        )
        
    except Exception as e:
        logging.error(f"Unexpected error: {str(e)}")
        return func.HttpResponse(
            json.dumps({
                "error": "Internal server error",
                "status": "error",
                "message": "An unexpected error occurred"
            }),
            status_code=500,
            mimetype="application/json"
        )

@app.route(route="health", methods=["GET"])
def health_check(req: func.HttpRequest) -> func.HttpResponse:
    """
    Health check endpoint to verify the function is running
    """
    logging.info('Health check endpoint triggered.')
    
    try:
        # Test database connection
        db_manager = DatabaseManager()
        with db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
        
        return func.HttpResponse(
            json.dumps({
                "status": "healthy",
                "message": "Function is running and database is accessible",
                "endpoints": {
                    "translate": "/api/translate-loinc?loinc_code=<LOINC_CODE>",
                    "health": "/api/health"
                }
            }),
            status_code=200,
            mimetype="application/json"
        )
        
    except Exception as e:
        logging.error(f"Health check failed: {str(e)}")
        return func.HttpResponse(
            json.dumps({
                "status": "unhealthy",
                "message": "Database connection failed",
                "error": str(e)
            }),
            status_code=503,
            mimetype="application/json"
        )