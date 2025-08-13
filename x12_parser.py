"""
X12 837 Healthcare Claim Parser

This module parses X12 837 Professional Healthcare Claims and extracts
relevant data for FHIR conversion.
"""

import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import logging


class X12_837_Parser:
    """Parser for X12 837 Professional Healthcare Claims"""
    
    def __init__(self):
        self.segment_separator = '*'
        self.element_separator = '~'
        self.sub_element_separator = ':'
        
    def parse(self, x12_data: str) -> Dict[str, Any]:
        """
        Parse X12 837 data and extract structured information
        
        Args:
            x12_data: Raw X12 837 string
            
        Returns:
            Dictionary containing parsed claim data
        """
        logging.info("Starting X12 837 parsing")
        
        # Clean and validate input
        x12_data = self._clean_x12_data(x12_data)
        
        # Split into segments
        segments = self._split_segments(x12_data)
        
        # Parse segments
        parsed_data = {
            "interchange": self._parse_interchange(segments),
            "functional_group": self._parse_functional_group(segments),
            "transaction_set": self._parse_transaction_set(segments),
            "submitter": self._parse_submitter(segments),
            "receiver": self._parse_receiver(segments),
            "provider": self._parse_provider(segments),
            "subscriber": self._parse_subscriber(segments),
            "patient": self._parse_patient(segments),
            "claims": self._parse_claims(segments),
            "raw_segments": segments
        }
        
        logging.info(f"Parsed {len(parsed_data.get('claims', []))} claims from X12 837")
        
        return parsed_data
    
    def _clean_x12_data(self, x12_data: str) -> str:
        """Clean and validate X12 data"""
        if not x12_data or not x12_data.strip():
            raise ValueError("X12 data cannot be empty")
        
        # Remove extra whitespace and line breaks
        x12_data = re.sub(r'\s+', ' ', x12_data.strip())
        
        # Validate basic X12 structure
        if not x12_data.startswith('ISA'):
            raise ValueError("X12 data must start with ISA segment")
        
        return x12_data
    
    def _split_segments(self, x12_data: str) -> List[str]:
        """Split X12 data into individual segments"""
        segments = []
        
        # Split by segment terminator
        raw_segments = x12_data.split(self.element_separator)
        
        for segment in raw_segments:
            segment = segment.strip()
            if segment:
                segments.append(segment)
        
        return segments
    
    def _parse_segment(self, segment: str) -> List[str]:
        """Parse a single segment into elements"""
        return segment.split(self.segment_separator)
    
    def _parse_interchange(self, segments: List[str]) -> Dict[str, Any]:
        """Parse ISA (Interchange) segment"""
        isa_segment = None
        iea_segment = None
        
        for segment in segments:
            if segment.startswith('ISA'):
                isa_segment = self._parse_segment(segment)
            elif segment.startswith('IEA'):
                iea_segment = self._parse_segment(segment)
        
        if not isa_segment:
            raise ValueError("Missing ISA segment")
        
        return {
            "authorization_qualifier": isa_segment[1] if len(isa_segment) > 1 else "",
            "authorization_info": isa_segment[2] if len(isa_segment) > 2 else "",
            "security_qualifier": isa_segment[3] if len(isa_segment) > 3 else "",
            "security_info": isa_segment[4] if len(isa_segment) > 4 else "",
            "sender_id_qualifier": isa_segment[5] if len(isa_segment) > 5 else "",
            "sender_id": isa_segment[6] if len(isa_segment) > 6 else "",
            "receiver_id_qualifier": isa_segment[7] if len(isa_segment) > 7 else "",
            "receiver_id": isa_segment[8] if len(isa_segment) > 8 else "",
            "date": isa_segment[9] if len(isa_segment) > 9 else "",
            "time": isa_segment[10] if len(isa_segment) > 10 else "",
            "version": isa_segment[12] if len(isa_segment) > 12 else "",
            "control_number": isa_segment[13] if len(isa_segment) > 13 else ""
        }
    
    def _parse_functional_group(self, segments: List[str]) -> Dict[str, Any]:
        """Parse GS (Functional Group) segment"""
        gs_segment = None
        
        for segment in segments:
            if segment.startswith('GS'):
                gs_segment = self._parse_segment(segment)
                break
        
        if not gs_segment:
            return {}
        
        return {
            "functional_id": gs_segment[1] if len(gs_segment) > 1 else "",
            "application_sender": gs_segment[2] if len(gs_segment) > 2 else "",
            "application_receiver": gs_segment[3] if len(gs_segment) > 3 else "",
            "date": gs_segment[4] if len(gs_segment) > 4 else "",
            "time": gs_segment[5] if len(gs_segment) > 5 else "",
            "control_number": gs_segment[6] if len(gs_segment) > 6 else "",
            "agency_code": gs_segment[7] if len(gs_segment) > 7 else "",
            "version": gs_segment[8] if len(gs_segment) > 8 else ""
        }
    
    def _parse_transaction_set(self, segments: List[str]) -> Dict[str, Any]:
        """Parse ST (Transaction Set) segment"""
        st_segment = None
        
        for segment in segments:
            if segment.startswith('ST'):
                st_segment = self._parse_segment(segment)
                break
        
        if not st_segment:
            return {}
        
        return {
            "transaction_set_id": st_segment[1] if len(st_segment) > 1 else "",
            "control_number": st_segment[2] if len(st_segment) > 2 else "",
            "implementation_guide": st_segment[3] if len(st_segment) > 3 else ""
        }
    
    def _parse_submitter(self, segments: List[str]) -> Dict[str, Any]:
        """Parse submitter information (NM1*41)"""
        submitter = {}
        
        for i, segment in enumerate(segments):
            if segment.startswith('NM1') and '*41*' in segment:
                elements = self._parse_segment(segment)
                submitter = {
                    "entity_type": elements[2] if len(elements) > 2 else "",
                    "name": elements[3] if len(elements) > 3 else "",
                    "first_name": elements[4] if len(elements) > 4 else "",
                    "identification_qualifier": elements[8] if len(elements) > 8 else "",
                    "identification": elements[9] if len(elements) > 9 else ""
                }
                
                # Look for address and contact info in following segments
                submitter.update(self._parse_address_and_contact(segments, i + 1))
                break
        
        return submitter
    
    def _parse_receiver(self, segments: List[str]) -> Dict[str, Any]:
        """Parse receiver information (NM1*40)"""
        receiver = {}
        
        for i, segment in enumerate(segments):
            if segment.startswith('NM1') and '*40*' in segment:
                elements = self._parse_segment(segment)
                receiver = {
                    "entity_type": elements[2] if len(elements) > 2 else "",
                    "name": elements[3] if len(elements) > 3 else "",
                    "identification_qualifier": elements[8] if len(elements) > 8 else "",
                    "identification": elements[9] if len(elements) > 9 else ""
                }
                break
        
        return receiver
    
    def _parse_provider(self, segments: List[str]) -> Dict[str, Any]:
        """Parse billing provider information (NM1*85)"""
        provider = {}
        
        for i, segment in enumerate(segments):
            if segment.startswith('NM1') and '*85*' in segment:
                elements = self._parse_segment(segment)
                provider = {
                    "entity_type": elements[2] if len(elements) > 2 else "",
                    "name": elements[3] if len(elements) > 3 else "",
                    "first_name": elements[4] if len(elements) > 4 else "",
                    "identification_qualifier": elements[8] if len(elements) > 8 else "",
                    "identification": elements[9] if len(elements) > 9 else ""
                }
                
                # Look for address and contact info
                provider.update(self._parse_address_and_contact(segments, i + 1))
                break
        
        return provider
    
    def _parse_subscriber(self, segments: List[str]) -> Dict[str, Any]:
        """Parse subscriber information (NM1*IL)"""
        subscriber = {}
        
        for i, segment in enumerate(segments):
            if segment.startswith('NM1') and '*IL*' in segment:
                elements = self._parse_segment(segment)
                subscriber = {
                    "entity_type": elements[2] if len(elements) > 2 else "",
                    "last_name": elements[3] if len(elements) > 3 else "",
                    "first_name": elements[4] if len(elements) > 4 else "",
                    "middle_initial": elements[5] if len(elements) > 5 else "",
                    "identification_qualifier": elements[8] if len(elements) > 8 else "",
                    "identification": elements[9] if len(elements) > 9 else ""
                }
                
                # Look for demographics in following segments
                subscriber.update(self._parse_demographics(segments, i + 1))
                break
        
        return subscriber
    
    def _parse_patient(self, segments: List[str]) -> Dict[str, Any]:
        """Parse patient information (NM1*QC)"""
        patient = {}
        
        for i, segment in enumerate(segments):
            if segment.startswith('NM1') and '*QC*' in segment:
                elements = self._parse_segment(segment)
                patient = {
                    "entity_type": elements[2] if len(elements) > 2 else "",
                    "last_name": elements[3] if len(elements) > 3 else "",
                    "first_name": elements[4] if len(elements) > 4 else "",
                    "middle_initial": elements[5] if len(elements) > 5 else "",
                    "identification_qualifier": elements[8] if len(elements) > 8 else "",
                    "identification": elements[9] if len(elements) > 9 else ""
                }
                
                # Look for demographics
                patient.update(self._parse_demographics(segments, i + 1))
                break
        
        return patient
    
    def _parse_claims(self, segments: List[str]) -> List[Dict[str, Any]]:
        """Parse claim information (CLM segments)"""
        claims = []
        
        for i, segment in enumerate(segments):
            if segment.startswith('CLM'):
                claim = self._parse_single_claim(segments, i)
                if claim:
                    claims.append(claim)
        
        return claims
    
    def _parse_single_claim(self, segments: List[str], start_index: int) -> Dict[str, Any]:
        """Parse a single claim starting from CLM segment"""
        clm_segment = self._parse_segment(segments[start_index])
        
        claim = {
            "claim_id": clm_segment[1] if len(clm_segment) > 1 else "",
            "charge_amount": clm_segment[2] if len(clm_segment) > 2 else "",
            "place_of_service": clm_segment[5] if len(clm_segment) > 5 else "",
            "provider_signature": clm_segment[6] if len(clm_segment) > 6 else "",
            "assignment_of_benefits": clm_segment[7] if len(clm_segment) > 7 else "",
            "release_of_information": clm_segment[8] if len(clm_segment) > 8 else "",
            "service_lines": []
        }
        
        # Parse service lines (SV1 segments)
        for j in range(start_index + 1, len(segments)):
            segment = segments[j]
            
            if segment.startswith('CLM'):  # Next claim
                break
            elif segment.startswith('SV1'):
                service_line = self._parse_service_line(segment)
                claim["service_lines"].append(service_line)
            elif segment.startswith('DTP'):
                # Parse date information
                dtp_elements = self._parse_segment(segment)
                if len(dtp_elements) > 3:
                    date_qualifier = dtp_elements[1]
                    date_value = dtp_elements[3]
                    
                    if date_qualifier == "472":  # Service date
                        claim["service_date"] = self._format_date(date_value)
        
        return claim
    
    def _parse_service_line(self, segment: str) -> Dict[str, Any]:
        """Parse SV1 service line segment"""
        elements = self._parse_segment(segment)
        
        return {
            "procedure_code": elements[1] if len(elements) > 1 else "",
            "line_charge": elements[2] if len(elements) > 2 else "",
            "units": elements[3] if len(elements) > 3 else "",
            "place_of_service": elements[4] if len(elements) > 4 else "",
            "diagnosis_pointer": elements[7] if len(elements) > 7 else ""
        }
    
    def _parse_address_and_contact(self, segments: List[str], start_index: int) -> Dict[str, Any]:
        """Parse address (N3/N4) and contact (PER) information following an entity"""
        info = {}
        
        for i in range(start_index, min(start_index + 10, len(segments))):
            segment = segments[i]
            
            if segment.startswith('N3'):  # Address line
                elements = self._parse_segment(segment)
                info["address_line_1"] = elements[1] if len(elements) > 1 else ""
                info["address_line_2"] = elements[2] if len(elements) > 2 else ""
            elif segment.startswith('N4'):  # City, state, zip
                elements = self._parse_segment(segment)
                info["city"] = elements[1] if len(elements) > 1 else ""
                info["state"] = elements[2] if len(elements) > 2 else ""
                info["zip"] = elements[3] if len(elements) > 3 else ""
            elif segment.startswith('PER'):  # Contact information
                elements = self._parse_segment(segment)
                info["contact_function"] = elements[1] if len(elements) > 1 else ""
                info["contact_name"] = elements[2] if len(elements) > 2 else ""
                info["phone"] = elements[4] if len(elements) > 4 else ""
            elif segment.startswith('NM1'):  # Next entity
                break
        
        return info
    
    def _parse_demographics(self, segments: List[str], start_index: int) -> Dict[str, Any]:
        """Parse demographic information (DMG segment)"""
        demographics = {}
        
        for i in range(start_index, min(start_index + 5, len(segments))):
            segment = segments[i]
            
            if segment.startswith('DMG'):
                elements = self._parse_segment(segment)
                demographics["date_of_birth"] = self._format_date(elements[2]) if len(elements) > 2 else ""
                demographics["gender"] = elements[3] if len(elements) > 3 else ""
                break
            elif segment.startswith('NM1'):  # Next entity
                break
        
        return demographics
    
    def _format_date(self, date_str: str) -> str:
        """Format X12 date (CCYYMMDD or CCYYMM) to ISO format"""
        if not date_str:
            return ""
        
        try:
            if len(date_str) == 8:  # CCYYMMDD
                return f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"
            elif len(date_str) == 6:  # CCYYMM
                return f"{date_str[:4]}-{date_str[4:6]}-01"
            else:
                return date_str
        except:
            return date_str