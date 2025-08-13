"""
FHIR Bundle Builder for X12 837 Healthcare Claims

This module converts parsed X12 837 data into FHIR R4 compliant Bundle resources.
"""

import json
import uuid
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging


class FHIRBundleBuilder:
    """Builder for creating FHIR Bundle from X12 837 data"""
    
    def __init__(self):
        self.fhir_version = "4.0.1"
        
    def build_bundle(self, x12_data: Dict[str, Any], transaction_id: str) -> Dict[str, Any]:
        """
        Build FHIR Bundle from parsed X12 837 data
        
        Args:
            x12_data: Parsed X12 837 data
            transaction_id: Unique transaction identifier
            
        Returns:
            FHIR Bundle dictionary
        """
        logging.info(f"Building FHIR Bundle for transaction: {transaction_id}")
        
        # Create bundle
        bundle = self._create_bundle_header(transaction_id)
        
        # Build resources
        resources = []
        
        # Create Organization resources (Provider, Submitter)
        provider_org = self._create_provider_organization(x12_data.get("provider", {}))
        if provider_org:
            resources.append(provider_org)
        
        submitter_org = self._create_submitter_organization(x12_data.get("submitter", {}))
        if submitter_org:
            resources.append(submitter_org)
        
        # Create Patient resource
        patient = self._create_patient(x12_data.get("patient", {}), x12_data.get("subscriber", {}))
        if patient:
            resources.append(patient)
        
        # Create Practitioner resource (if provider is individual)
        practitioner = self._create_practitioner(x12_data.get("provider", {}))
        if practitioner:
            resources.append(practitioner)
        
        # Create Coverage resource
        coverage = self._create_coverage(x12_data.get("subscriber", {}), patient)
        if coverage:
            resources.append(coverage)
        
        # Create Claim resources
        claims = x12_data.get("claims", [])
        for i, claim_data in enumerate(claims):
            claim = self._create_claim(claim_data, patient, provider_org, coverage, i)
            if claim:
                resources.append(claim)
        
        # Add resources to bundle
        bundle["entry"] = []
        for resource in resources:
            bundle["entry"].append({
                "fullUrl": f"urn:uuid:{resource['id']}",
                "resource": resource
            })
        
        bundle["total"] = len(resources)
        
        logging.info(f"Created FHIR Bundle with {len(resources)} resources")
        
        return bundle
    
    def _create_bundle_header(self, transaction_id: str) -> Dict[str, Any]:
        """Create FHIR Bundle header"""
        return {
            "resourceType": "Bundle",
            "id": str(uuid.uuid4()),
            "meta": {
                "versionId": "1",
                "lastUpdated": datetime.utcnow().isoformat() + "Z",
                "profile": ["http://hl7.org/fhir/StructureDefinition/Bundle"]
            },
            "identifier": {
                "system": "urn:ietf:rfc:3986",
                "value": f"urn:uuid:{transaction_id}"
            },
            "type": "collection",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    
    def _create_provider_organization(self, provider_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create Organization resource for healthcare provider"""
        if not provider_data or not provider_data.get("name"):
            return None
        
        org_id = str(uuid.uuid4())
        
        organization = {
            "resourceType": "Organization",
            "id": org_id,
            "meta": {
                "profile": ["http://hl7.org/fhir/StructureDefinition/Organization"]
            },
            "active": True,
            "type": [{
                "coding": [{
                    "system": "http://terminology.hl7.org/CodeSystem/organization-type",
                    "code": "prov",
                    "display": "Healthcare Provider"
                }]
            }],
            "name": provider_data.get("name", ""),
            "telecom": [],
            "address": []
        }
        
        # Add identifier if present
        if provider_data.get("identification"):
            organization["identifier"] = [{
                "use": "official",
                "type": {
                    "coding": [{
                        "system": "http://terminology.hl7.org/CodeSystem/v2-0203",
                        "code": "PRN",
                        "display": "Provider number"
                    }]
                },
                "system": self._get_identifier_system(provider_data.get("identification_qualifier", "")),
                "value": provider_data.get("identification", "")
            }]
        
        # Add phone if present
        if provider_data.get("phone"):
            organization["telecom"].append({
                "system": "phone",
                "value": provider_data.get("phone"),
                "use": "work"
            })
        
        # Add address if present
        address = self._build_address(provider_data)
        if address:
            organization["address"].append(address)
        
        return organization
    
    def _create_submitter_organization(self, submitter_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create Organization resource for claim submitter"""
        if not submitter_data or not submitter_data.get("name"):
            return None
        
        org_id = str(uuid.uuid4())
        
        organization = {
            "resourceType": "Organization",
            "id": org_id,
            "meta": {
                "profile": ["http://hl7.org/fhir/StructureDefinition/Organization"]
            },
            "active": True,
            "type": [{
                "coding": [{
                    "system": "http://terminology.hl7.org/CodeSystem/organization-type",
                    "code": "ins",
                    "display": "Insurance Company"
                }]
            }],
            "name": submitter_data.get("name", "")
        }
        
        # Add identifier if present
        if submitter_data.get("identification"):
            organization["identifier"] = [{
                "use": "official",
                "system": self._get_identifier_system(submitter_data.get("identification_qualifier", "")),
                "value": submitter_data.get("identification", "")
            }]
        
        return organization
    
    def _create_patient(self, patient_data: Dict[str, Any], subscriber_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create Patient resource"""
        # Use patient data if available, otherwise use subscriber data
        data = patient_data if patient_data.get("last_name") else subscriber_data
        
        if not data or not data.get("last_name"):
            return None
        
        patient_id = str(uuid.uuid4())
        
        patient = {
            "resourceType": "Patient",
            "id": patient_id,
            "meta": {
                "profile": ["http://hl7.org/fhir/StructureDefinition/Patient"]
            },
            "active": True,
            "name": [{
                "use": "official",
                "family": data.get("last_name", ""),
                "given": [data.get("first_name", "")] if data.get("first_name") else []
            }]
        }
        
        # Add middle initial to given names if present
        if data.get("middle_initial"):
            patient["name"][0]["given"].append(data.get("middle_initial"))
        
        # Add identifier if present
        if data.get("identification"):
            patient["identifier"] = [{
                "use": "usual",
                "type": {
                    "coding": [{
                        "system": "http://terminology.hl7.org/CodeSystem/v2-0203",
                        "code": "MR",
                        "display": "Medical record number"
                    }]
                },
                "system": self._get_identifier_system(data.get("identification_qualifier", "")),
                "value": data.get("identification", "")
            }]
        
        # Add birth date if present
        if data.get("date_of_birth"):
            patient["birthDate"] = data.get("date_of_birth")
        
        # Add gender if present
        gender = self._map_gender(data.get("gender", ""))
        if gender:
            patient["gender"] = gender
        
        return patient
    
    def _create_practitioner(self, provider_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create Practitioner resource if provider is an individual"""
        # Only create if provider has first name (indicating individual)
        if not provider_data.get("first_name"):
            return None
        
        practitioner_id = str(uuid.uuid4())
        
        practitioner = {
            "resourceType": "Practitioner",
            "id": practitioner_id,
            "meta": {
                "profile": ["http://hl7.org/fhir/StructureDefinition/Practitioner"]
            },
            "active": True,
            "name": [{
                "use": "official",
                "family": provider_data.get("name", ""),
                "given": [provider_data.get("first_name", "")]
            }]
        }
        
        # Add identifier if present
        if provider_data.get("identification"):
            practitioner["identifier"] = [{
                "use": "official",
                "type": {
                    "coding": [{
                        "system": "http://terminology.hl7.org/CodeSystem/v2-0203",
                        "code": "NPI",
                        "display": "National provider identifier"
                    }]
                },
                "system": "http://hl7.org/fhir/sid/us-npi",
                "value": provider_data.get("identification", "")
            }]
        
        return practitioner
    
    def _create_coverage(self, subscriber_data: Dict[str, Any], patient: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Create Coverage resource"""
        if not subscriber_data or not patient:
            return None
        
        coverage_id = str(uuid.uuid4())
        
        coverage = {
            "resourceType": "Coverage",
            "id": coverage_id,
            "meta": {
                "profile": ["http://hl7.org/fhir/StructureDefinition/Coverage"]
            },
            "status": "active",
            "beneficiary": {
                "reference": f"Patient/{patient['id']}"
            },
            "relationship": {
                "coding": [{
                    "system": "http://terminology.hl7.org/CodeSystem/subscriber-relationship",
                    "code": "self",
                    "display": "Self"
                }]
            }
        }
        
        # Add subscriber ID if present
        if subscriber_data.get("identification"):
            coverage["subscriberId"] = subscriber_data.get("identification", "")
        
        return coverage
    
    def _create_claim(self, claim_data: Dict[str, Any], patient: Optional[Dict[str, Any]], 
                     provider: Optional[Dict[str, Any]], coverage: Optional[Dict[str, Any]], 
                     claim_index: int) -> Optional[Dict[str, Any]]:
        """Create Claim resource"""
        if not claim_data or not patient:
            return None
        
        claim_id = str(uuid.uuid4())
        
        claim = {
            "resourceType": "Claim",
            "id": claim_id,
            "meta": {
                "profile": ["http://hl7.org/fhir/StructureDefinition/Claim"]
            },
            "status": "active",
            "type": {
                "coding": [{
                    "system": "http://terminology.hl7.org/CodeSystem/claim-type",
                    "code": "professional",
                    "display": "Professional"
                }]
            },
            "use": "claim",
            "patient": {
                "reference": f"Patient/{patient['id']}"
            },
            "created": datetime.utcnow().isoformat() + "Z",
            "priority": {
                "coding": [{
                    "system": "http://terminology.hl7.org/CodeSystem/processpriority",
                    "code": "normal",
                    "display": "Normal"
                }]
            }
        }
        
        # Add claim identifier
        if claim_data.get("claim_id"):
            claim["identifier"] = [{
                "use": "official",
                "system": "urn:oid:2.16.840.1.113883.3.249.1.1",
                "value": claim_data.get("claim_id", "")
            }]
        
        # Add provider reference
        if provider:
            claim["provider"] = {
                "reference": f"Organization/{provider['id']}"
            }
        
        # Add coverage reference
        if coverage:
            claim["insurance"] = [{
                "sequence": 1,
                "focal": True,
                "coverage": {
                    "reference": f"Coverage/{coverage['id']}"
                }
            }]
        
        # Add total charge
        if claim_data.get("charge_amount"):
            try:
                total_amount = float(claim_data.get("charge_amount", "0"))
                claim["total"] = {
                    "value": total_amount,
                    "currency": "USD"
                }
            except ValueError:
                pass
        
        # Add service date
        if claim_data.get("service_date"):
            claim["billablePeriod"] = {
                "start": claim_data.get("service_date"),
                "end": claim_data.get("service_date")
            }
        
        # Add service lines as claim items
        service_lines = claim_data.get("service_lines", [])
        if service_lines:
            claim["item"] = []
            
            for i, service_line in enumerate(service_lines):
                item = self._create_claim_item(service_line, i + 1)
                if item:
                    claim["item"].append(item)
        
        return claim
    
    def _create_claim_item(self, service_line: Dict[str, Any], sequence: int) -> Optional[Dict[str, Any]]:
        """Create claim item from service line"""
        if not service_line:
            return None
        
        item = {
            "sequence": sequence,
            "category": {
                "coding": [{
                    "system": "http://terminology.hl7.org/CodeSystem/ex-benefitcategory",
                    "code": "medical",
                    "display": "Medical Care"
                }]
            }
        }
        
        # Add procedure code
        procedure_code = service_line.get("procedure_code", "")
        if procedure_code:
            # Parse procedure code (might be in format HC:99213 or just 99213)
            if ':' in procedure_code:
                code_system, code_value = procedure_code.split(':', 1)
                system_url = self._get_procedure_code_system(code_system)
            else:
                code_value = procedure_code
                system_url = "http://www.ama-assn.org/go/cpt"  # Default to CPT
            
            item["productOrService"] = {
                "coding": [{
                    "system": system_url,
                    "code": code_value
                }]
            }
        
        # Add quantity/units
        if service_line.get("units"):
            try:
                quantity = float(service_line.get("units", "1"))
                item["quantity"] = {
                    "value": quantity
                }
            except ValueError:
                pass
        
        # Add unit price
        if service_line.get("line_charge"):
            try:
                unit_price = float(service_line.get("line_charge", "0"))
                item["unitPrice"] = {
                    "value": unit_price,
                    "currency": "USD"
                }
            except ValueError:
                pass
        
        return item
    
    def _build_address(self, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Build FHIR address from X12 address data"""
        if not data.get("address_line_1") and not data.get("city"):
            return None
        
        address = {
            "use": "work",
            "type": "physical",
            "line": []
        }
        
        if data.get("address_line_1"):
            address["line"].append(data.get("address_line_1"))
        
        if data.get("address_line_2"):
            address["line"].append(data.get("address_line_2"))
        
        if data.get("city"):
            address["city"] = data.get("city")
        
        if data.get("state"):
            address["state"] = data.get("state")
        
        if data.get("zip"):
            address["postalCode"] = data.get("zip")
        
        address["country"] = "US"
        
        return address
    
    def _get_identifier_system(self, qualifier: str) -> str:
        """Map X12 identifier qualifier to FHIR system URL"""
        qualifier_map = {
            "XX": "http://hl7.org/fhir/sid/us-npi",
            "34": "http://hl7.org/fhir/sid/us-ssn",
            "HN": "urn:oid:2.16.840.1.113883.3.249.1.1",
            "1P": "http://hl7.org/fhir/sid/us-npi",
            "SY": "http://hl7.org/fhir/sid/us-ssn"
        }
        
        return qualifier_map.get(qualifier, f"urn:oid:2.16.840.1.113883.3.249.1.{qualifier}")
    
    def _get_procedure_code_system(self, code_system: str) -> str:
        """Map procedure code system to FHIR system URL"""
        system_map = {
            "HC": "https://www.cms.gov/Medicare/Coding/HCPCSReleaseCodeSets",
            "CPT": "http://www.ama-assn.org/go/cpt",
            "ICD10": "http://hl7.org/fhir/sid/icd-10-cm"
        }
        
        return system_map.get(code_system.upper(), "http://www.ama-assn.org/go/cpt")
    
    def _map_gender(self, x12_gender: str) -> Optional[str]:
        """Map X12 gender code to FHIR gender"""
        gender_map = {
            "M": "male",
            "F": "female",
            "U": "unknown"
        }
        
        return gender_map.get(x12_gender.upper())