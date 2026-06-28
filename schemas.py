from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Ambulances(BaseModel):
    facility_id: int
    vehicle_number: str
    vehicle_type: Optional[str]=None
    driver_staff_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    gps_lat: Optional[float]=None
    gps_lng: Optional[float]=None
    last_location_updated_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAmbulances(BaseModel):
    facility_id: int
    vehicle_number: str
    vehicle_type: Optional[str]=None
    driver_staff_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    gps_lat: Optional[float]=None
    gps_lng: Optional[float]=None
    last_location_updated_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AuditLogs(BaseModel):
    user_id: int
    facility_id: Optional[Union[int, float]]=None
    action: str
    table_name: str
    record_id: Optional[Union[int, float]]=None
    old_values: Optional[str]=None
    new_values: Optional[str]=None
    ip_address: Optional[str]=None
    user_agent: Optional[str]=None
    action_dt: Optional[Any]=None


class ReadAuditLogs(BaseModel):
    user_id: int
    facility_id: Optional[Union[int, float]]=None
    action: str
    table_name: str
    record_id: Optional[Union[int, float]]=None
    old_values: Optional[str]=None
    new_values: Optional[str]=None
    ip_address: Optional[str]=None
    user_agent: Optional[str]=None
    action_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Beds(BaseModel):
    ward_id: int
    facility_id: int
    bed_number: str
    status: Optional[str]=None
    current_patient_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadBeds(BaseModel):
    ward_id: int
    facility_id: int
    bed_number: str
    status: Optional[str]=None
    current_patient_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DrugIndentItems(BaseModel):
    indent_request_id: int
    drug_inventory_id: int
    drug_name: str
    drug_code: Optional[str]=None
    requested_quantity: int
    approved_quantity: Optional[Union[int, float]]=None
    dispatched_quantity: Optional[Union[int, float]]=None
    received_quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadDrugIndentItems(BaseModel):
    indent_request_id: int
    drug_inventory_id: int
    drug_name: str
    drug_code: Optional[str]=None
    requested_quantity: int
    approved_quantity: Optional[Union[int, float]]=None
    dispatched_quantity: Optional[Union[int, float]]=None
    received_quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DrugIndentRequests(BaseModel):
    facility_id: int
    requested_by_user_id: int
    approved_by_user_id: Optional[Union[int, float]]=None
    district_store_user_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    total_items: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    requested_dt: Optional[Any]=None
    approved_dt: Optional[Any]=None
    dispatched_dt: Optional[Any]=None
    received_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadDrugIndentRequests(BaseModel):
    facility_id: int
    requested_by_user_id: int
    approved_by_user_id: Optional[Union[int, float]]=None
    district_store_user_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    total_items: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    requested_dt: Optional[Any]=None
    approved_dt: Optional[Any]=None
    dispatched_dt: Optional[Any]=None
    received_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DrugInventory(BaseModel):
    facility_id: int
    drug_name: str
    drug_code: Optional[str]=None
    batch_number: Optional[str]=None
    quantity_available: int
    minimum_threshold: Optional[Union[int, float]]=None
    unit_of_measure: Optional[str]=None
    scheme_category: Optional[str]=None
    expiry_date: Optional[Any]=None
    last_restocked_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadDrugInventory(BaseModel):
    facility_id: int
    drug_name: str
    drug_code: Optional[str]=None
    batch_number: Optional[str]=None
    quantity_available: int
    minimum_threshold: Optional[Union[int, float]]=None
    unit_of_measure: Optional[str]=None
    scheme_category: Optional[str]=None
    expiry_date: Optional[Any]=None
    last_restocked_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DutySchedules(BaseModel):
    staff_id: int
    facility_id: int
    schedule_date: Any
    shift: Optional[str]=None
    department: Optional[str]=None
    notes: Optional[str]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadDutySchedules(BaseModel):
    staff_id: int
    facility_id: int
    schedule_date: Any
    shift: Optional[str]=None
    department: Optional[str]=None
    notes: Optional[str]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EquipmentInventory(BaseModel):
    facility_id: int
    equipment_name: str
    equipment_code: Optional[str]=None
    category: Optional[str]=None
    serial_number: Optional[str]=None
    purchase_date: Optional[Any]=None
    warranty_expiry_date: Optional[Any]=None
    status: Optional[str]=None
    last_maintenance_date: Optional[Any]=None
    next_maintenance_date: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadEquipmentInventory(BaseModel):
    facility_id: int
    equipment_name: str
    equipment_code: Optional[str]=None
    category: Optional[str]=None
    serial_number: Optional[str]=None
    purchase_date: Optional[Any]=None
    warranty_expiry_date: Optional[Any]=None
    status: Optional[str]=None
    last_maintenance_date: Optional[Any]=None
    next_maintenance_date: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Facilities(BaseModel):
    facility_name: str
    facility_type: str
    district: str
    block: Optional[str]=None
    contact: Optional[str]=None
    bed_capacity: Optional[Union[int, float]]=None
    active_staff_count: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFacilities(BaseModel):
    facility_name: str
    facility_type: str
    district: str
    block: Optional[str]=None
    contact: Optional[str]=None
    bed_capacity: Optional[Union[int, float]]=None
    active_staff_count: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FacilitySchemes(BaseModel):
    facility_id: int
    scheme_id: int
    empanelment_date: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadFacilitySchemes(BaseModel):
    facility_id: int
    scheme_id: int
    empanelment_date: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class HealthSchemes(BaseModel):
    scheme_code: str
    scheme_name: str
    scheme_type: Optional[str]=None
    description: Optional[str]=None
    benefit_limit_amount: Optional[float]=None
    validity_months: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadHealthSchemes(BaseModel):
    scheme_code: str
    scheme_name: str
    scheme_type: Optional[str]=None
    description: Optional[str]=None
    benefit_limit_amount: Optional[float]=None
    validity_months: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ImmunizationRecords(BaseModel):
    patient_id: int
    facility_id: int
    administered_by_staff_id: Optional[Union[int, float]]=None
    vaccine_name: str
    vaccine_code: Optional[str]=None
    dose_number: Optional[Union[int, float]]=None
    administered_date: Any
    next_due_date: Optional[Any]=None
    batch_number: Optional[str]=None
    site: Optional[str]=None
    adverse_reaction_notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadImmunizationRecords(BaseModel):
    patient_id: int
    facility_id: int
    administered_by_staff_id: Optional[Union[int, float]]=None
    vaccine_name: str
    vaccine_code: Optional[str]=None
    dose_number: Optional[Union[int, float]]=None
    administered_date: Any
    next_due_date: Optional[Any]=None
    batch_number: Optional[str]=None
    site: Optional[str]=None
    adverse_reaction_notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class IpdAdmissions(BaseModel):
    visit_id: int
    patient_id: int
    facility_id: int
    ward_id: int
    bed_id: int
    attending_doctor_id: Optional[Union[int, float]]=None
    admission_diagnosis: Optional[str]=None
    scheme_authorization_code: Optional[str]=None
    admission_dt: Any
    expected_discharge_dt: Optional[Any]=None
    actual_discharge_dt: Optional[Any]=None
    discharge_summary: Optional[str]=None
    total_bill_amount: Optional[float]=None
    scheme_deduction_amount: Optional[float]=None
    net_payable_amount: Optional[float]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadIpdAdmissions(BaseModel):
    visit_id: int
    patient_id: int
    facility_id: int
    ward_id: int
    bed_id: int
    attending_doctor_id: Optional[Union[int, float]]=None
    admission_diagnosis: Optional[str]=None
    scheme_authorization_code: Optional[str]=None
    admission_dt: Any
    expected_discharge_dt: Optional[Any]=None
    actual_discharge_dt: Optional[Any]=None
    discharge_summary: Optional[str]=None
    total_bill_amount: Optional[float]=None
    scheme_deduction_amount: Optional[float]=None
    net_payable_amount: Optional[float]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LabTests(BaseModel):
    visit_id: int
    patient_id: int
    facility_id: int
    ordered_by_doctor_id: Optional[Union[int, float]]=None
    test_name: str
    test_code: Optional[str]=None
    status: Optional[str]=None
    result_value: Optional[str]=None
    result_unit: Optional[str]=None
    reference_range: Optional[str]=None
    is_abnormal: Optional[Union[int, float]]=None
    ordered_dt: Optional[Any]=None
    resulted_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadLabTests(BaseModel):
    visit_id: int
    patient_id: int
    facility_id: int
    ordered_by_doctor_id: Optional[Union[int, float]]=None
    test_name: str
    test_code: Optional[str]=None
    status: Optional[str]=None
    result_value: Optional[str]=None
    result_unit: Optional[str]=None
    reference_range: Optional[str]=None
    is_abnormal: Optional[Union[int, float]]=None
    ordered_dt: Optional[Any]=None
    resulted_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LeaveRequests(BaseModel):
    staff_id: int
    leave_type: Optional[str]=None
    from_date: Any
    to_date: Any
    total_days: Optional[Union[int, float]]=None
    reason: Optional[str]=None
    status: Optional[str]=None
    approved_by_user_id: Optional[Union[int, float]]=None
    applied_dt: Optional[Any]=None
    approved_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadLeaveRequests(BaseModel):
    staff_id: int
    leave_type: Optional[str]=None
    from_date: Any
    to_date: Any
    total_days: Optional[Union[int, float]]=None
    reason: Optional[str]=None
    status: Optional[str]=None
    approved_by_user_id: Optional[Union[int, float]]=None
    applied_dt: Optional[Any]=None
    approved_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MaintenanceRequests(BaseModel):
    equipment_id: int
    facility_id: int
    reported_by_user_id: int
    issue_description: str
    priority: Optional[str]=None
    status: Optional[str]=None
    resolved_by_user_id: Optional[Union[int, float]]=None
    reported_dt: Optional[Any]=None
    resolved_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadMaintenanceRequests(BaseModel):
    equipment_id: int
    facility_id: int
    reported_by_user_id: int
    issue_description: str
    priority: Optional[str]=None
    status: Optional[str]=None
    resolved_by_user_id: Optional[Union[int, float]]=None
    reported_dt: Optional[Any]=None
    resolved_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OpdTokens(BaseModel):
    visit_id: int
    patient_id: int
    facility_id: int
    token_number: str
    department: Optional[str]=None
    doctor_id: Optional[Union[int, float]]=None
    priority_flag: Optional[str]=None
    status: Optional[str]=None
    estimated_wait_minutes: Optional[Union[int, float]]=None
    sms_sent: Optional[Union[int, float]]=None
    token_issued_dt: Optional[Any]=None
    called_dt: Optional[Any]=None
    completed_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadOpdTokens(BaseModel):
    visit_id: int
    patient_id: int
    facility_id: int
    token_number: str
    department: Optional[str]=None
    doctor_id: Optional[Union[int, float]]=None
    priority_flag: Optional[str]=None
    status: Optional[str]=None
    estimated_wait_minutes: Optional[Union[int, float]]=None
    sms_sent: Optional[Union[int, float]]=None
    token_issued_dt: Optional[Any]=None
    called_dt: Optional[Any]=None
    completed_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Patients(BaseModel):
    aadhaar_number: Optional[str]=None
    jan_aadhaar_id: Optional[str]=None
    full_name: str
    dob: Optional[str]=None
    gender: Optional[str]=None
    mobile: Optional[str]=None
    village: Optional[str]=None
    block: Optional[str]=None
    district: Optional[str]=None
    facility_id: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPatients(BaseModel):
    aadhaar_number: Optional[str]=None
    jan_aadhaar_id: Optional[str]=None
    full_name: str
    dob: Optional[str]=None
    gender: Optional[str]=None
    mobile: Optional[str]=None
    village: Optional[str]=None
    block: Optional[str]=None
    district: Optional[str]=None
    facility_id: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PrescriptionItems(BaseModel):
    prescription_id: int
    drug_inventory_id: Optional[Union[int, float]]=None
    drug_name: str
    drug_code: Optional[str]=None
    dosage: Optional[str]=None
    frequency: Optional[str]=None
    duration_days: Optional[Union[int, float]]=None
    quantity_prescribed: int
    quantity_dispensed: Optional[Union[int, float]]=None
    is_scheme_covered: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadPrescriptionItems(BaseModel):
    prescription_id: int
    drug_inventory_id: Optional[Union[int, float]]=None
    drug_name: str
    drug_code: Optional[str]=None
    dosage: Optional[str]=None
    frequency: Optional[str]=None
    duration_days: Optional[Union[int, float]]=None
    quantity_prescribed: int
    quantity_dispensed: Optional[Union[int, float]]=None
    is_scheme_covered: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Prescriptions(BaseModel):
    visit_id: int
    patient_id: int
    prescribed_by_doctor_id: Optional[Union[int, float]]=None
    facility_id: int
    status: Optional[str]=None
    notes: Optional[str]=None
    prescribed_dt: Optional[Any]=None
    dispensed_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadPrescriptions(BaseModel):
    visit_id: int
    patient_id: int
    prescribed_by_doctor_id: Optional[Union[int, float]]=None
    facility_id: int
    status: Optional[str]=None
    notes: Optional[str]=None
    prescribed_dt: Optional[Any]=None
    dispensed_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ReportTemplates(BaseModel):
    template_name: str
    report_type: Optional[str]=None
    description: Optional[str]=None
    query_config: Optional[str]=None
    is_system_template: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadReportTemplates(BaseModel):
    template_name: str
    report_type: Optional[str]=None
    description: Optional[str]=None
    query_config: Optional[str]=None
    is_system_template: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ScheduledReports(BaseModel):
    template_id: int
    created_by_user_id: int
    frequency: str
    next_run_dt: Optional[Any]=None
    last_run_dt: Optional[Any]=None
    delivery_emails: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadScheduledReports(BaseModel):
    template_id: int
    created_by_user_id: int
    frequency: str
    next_run_dt: Optional[Any]=None
    last_run_dt: Optional[Any]=None
    delivery_emails: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SchemeClaims(BaseModel):
    enrollment_id: int
    patient_id: int
    visit_id: int
    facility_id: int
    claim_reference_number: Optional[str]=None
    claim_amount: float
    approved_amount: Optional[float]=None
    status: Optional[str]=None
    pre_auth_code: Optional[str]=None
    pre_auth_dt: Optional[Any]=None
    submitted_dt: Optional[Any]=None
    approved_dt: Optional[Any]=None
    rejection_reason: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSchemeClaims(BaseModel):
    enrollment_id: int
    patient_id: int
    visit_id: int
    facility_id: int
    claim_reference_number: Optional[str]=None
    claim_amount: float
    approved_amount: Optional[float]=None
    status: Optional[str]=None
    pre_auth_code: Optional[str]=None
    pre_auth_dt: Optional[Any]=None
    submitted_dt: Optional[Any]=None
    approved_dt: Optional[Any]=None
    rejection_reason: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SchemeEnrollments(BaseModel):
    patient_id: int
    scheme_id: int
    enrollment_number: Optional[str]=None
    enrollment_date: Any
    expiry_date: Optional[Any]=None
    benefit_limit: Optional[float]=None
    utilized_amount: Optional[float]=None
    claim_status: Optional[str]=None
    verified_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSchemeEnrollments(BaseModel):
    patient_id: int
    scheme_id: int
    enrollment_number: Optional[str]=None
    enrollment_date: Any
    expiry_date: Optional[Any]=None
    benefit_limit: Optional[float]=None
    utilized_amount: Optional[float]=None
    claim_status: Optional[str]=None
    verified_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StaffAttendance(BaseModel):
    staff_id: int
    facility_id: int
    attendance_date: Any
    check_in_dt: Optional[Any]=None
    check_out_dt: Optional[Any]=None
    status: Optional[str]=None
    remarks: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadStaffAttendance(BaseModel):
    staff_id: int
    facility_id: int
    attendance_date: Any
    check_in_dt: Optional[Any]=None
    check_out_dt: Optional[Any]=None
    status: Optional[str]=None
    remarks: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StaffMembers(BaseModel):
    user_id: Optional[Union[int, float]]=None
    facility_id: int
    employee_code: Optional[str]=None
    full_name: str
    designation: Optional[str]=None
    department: Optional[str]=None
    specialization: Optional[str]=None
    mobile: Optional[str]=None
    email: Optional[str]=None
    date_of_joining: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadStaffMembers(BaseModel):
    user_id: Optional[Union[int, float]]=None
    facility_id: int
    employee_code: Optional[str]=None
    full_name: str
    designation: Optional[str]=None
    department: Optional[str]=None
    specialization: Optional[str]=None
    mobile: Optional[str]=None
    email: Optional[str]=None
    date_of_joining: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserFacilityAccess(BaseModel):
    user_id: int
    facility_id: int
    access_level: Optional[str]=None
    granted_by_user_id: Optional[Union[int, float]]=None
    granted_dt: Optional[Any]=None
    revoked_dt: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadUserFacilityAccess(BaseModel):
    user_id: int
    facility_id: int
    access_level: Optional[str]=None
    granted_by_user_id: Optional[Union[int, float]]=None
    granted_dt: Optional[Any]=None
    revoked_dt: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Visits(BaseModel):
    patient_id: int
    facility_id: int
    visit_type: str
    status: str
    attending_doctor_id: Optional[Union[int, float]]=None
    department: Optional[str]=None
    chief_complaint: Optional[str]=None
    diagnosis_notes: Optional[str]=None
    referral_facility_id: Optional[Union[int, float]]=None
    visit_date_dt: Optional[Any]=None
    discharge_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadVisits(BaseModel):
    patient_id: int
    facility_id: int
    visit_type: str
    status: str
    attending_doctor_id: Optional[Union[int, float]]=None
    department: Optional[str]=None
    chief_complaint: Optional[str]=None
    diagnosis_notes: Optional[str]=None
    referral_facility_id: Optional[Union[int, float]]=None
    visit_date_dt: Optional[Any]=None
    discharge_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Wards(BaseModel):
    facility_id: int
    ward_name: str
    ward_type: Optional[str]=None
    total_beds: int
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadWards(BaseModel):
    facility_id: int
    ward_name: str
    ward_type: Optional[str]=None
    total_beds: int
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostLeaveRequests(BaseModel):
    staff_id: Union[int, float] = Field(...)
    leave_type: Optional[str]=None
    from_date: str = Field(..., max_length=100)
    to_date: str = Field(..., max_length=100)
    total_days: Optional[Union[int, float]]=None
    reason: Optional[str]=None
    status: Optional[str]=None
    approved_by_user_id: Optional[Union[int, float]]=None
    applied_dt: Optional[str]=None
    approved_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaveRequestsId(BaseModel):
    id: str = Field(..., max_length=100)
    staff_id: Union[int, float] = Field(...)
    leave_type: Optional[str]=None
    from_date: str = Field(..., max_length=100)
    to_date: str = Field(..., max_length=100)
    total_days: Optional[Union[int, float]]=None
    reason: Optional[str]=None
    status: Optional[str]=None
    approved_by_user_id: Optional[Union[int, float]]=None
    applied_dt: Optional[str]=None
    approved_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDrugIndentRequests(BaseModel):
    facility_id: Union[int, float] = Field(...)
    requested_by_user_id: Union[int, float] = Field(...)
    approved_by_user_id: Optional[Union[int, float]]=None
    district_store_user_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    total_items: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    requested_dt: Optional[str]=None
    approved_dt: Optional[str]=None
    dispatched_dt: Optional[str]=None
    received_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDrugIndentRequestsId(BaseModel):
    id: str = Field(..., max_length=100)
    facility_id: Union[int, float] = Field(...)
    requested_by_user_id: Union[int, float] = Field(...)
    approved_by_user_id: Optional[Union[int, float]]=None
    district_store_user_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    total_items: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    requested_dt: Optional[str]=None
    approved_dt: Optional[str]=None
    dispatched_dt: Optional[str]=None
    received_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPrescriptions(BaseModel):
    visit_id: Union[int, float] = Field(...)
    patient_id: Union[int, float] = Field(...)
    prescribed_by_doctor_id: Optional[Union[int, float]]=None
    facility_id: Union[int, float] = Field(...)
    status: Optional[str]=None
    notes: Optional[str]=None
    prescribed_dt: Optional[str]=None
    dispensed_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPrescriptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    visit_id: Union[int, float] = Field(...)
    patient_id: Union[int, float] = Field(...)
    prescribed_by_doctor_id: Optional[Union[int, float]]=None
    facility_id: Union[int, float] = Field(...)
    status: Optional[str]=None
    notes: Optional[str]=None
    prescribed_dt: Optional[str]=None
    dispensed_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDutySchedules(BaseModel):
    staff_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    schedule_date: str = Field(..., max_length=100)
    shift: Optional[str]=None
    department: Optional[str]=None
    notes: Optional[str]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostImmunizationRecords(BaseModel):
    patient_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    administered_by_staff_id: Optional[Union[int, float]]=None
    vaccine_name: str = Field(..., max_length=150)
    vaccine_code: Optional[str]=None
    dose_number: Optional[Union[int, float]]=None
    administered_date: str = Field(..., max_length=100)
    next_due_date: Optional[str]=None
    batch_number: Optional[str]=None
    site: Optional[str]=None
    adverse_reaction_notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutImmunizationRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    patient_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    administered_by_staff_id: Optional[Union[int, float]]=None
    vaccine_name: str = Field(..., max_length=150)
    vaccine_code: Optional[str]=None
    dose_number: Optional[Union[int, float]]=None
    administered_date: str = Field(..., max_length=100)
    next_due_date: Optional[str]=None
    batch_number: Optional[str]=None
    site: Optional[str]=None
    adverse_reaction_notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEquipmentInventory(BaseModel):
    facility_id: Union[int, float] = Field(...)
    equipment_name: str = Field(..., max_length=200)
    equipment_code: Optional[str]=None
    category: Optional[str]=None
    serial_number: Optional[str]=None
    purchase_date: Optional[str]=None
    warranty_expiry_date: Optional[str]=None
    status: Optional[str]=None
    last_maintenance_date: Optional[str]=None
    next_maintenance_date: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEquipmentInventoryId(BaseModel):
    id: str = Field(..., max_length=100)
    facility_id: Union[int, float] = Field(...)
    equipment_name: str = Field(..., max_length=200)
    equipment_code: Optional[str]=None
    category: Optional[str]=None
    serial_number: Optional[str]=None
    purchase_date: Optional[str]=None
    warranty_expiry_date: Optional[str]=None
    status: Optional[str]=None
    last_maintenance_date: Optional[str]=None
    next_maintenance_date: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHealthSchemes(BaseModel):
    scheme_code: str = Field(..., max_length=50)
    scheme_name: str = Field(..., max_length=200)
    scheme_type: Optional[str]=None
    description: Optional[str]=None
    benefit_limit_amount: Optional[Any]=None
    validity_months: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDrugIndentItems(BaseModel):
    indent_request_id: Union[int, float] = Field(...)
    drug_inventory_id: Union[int, float] = Field(...)
    drug_name: str = Field(..., max_length=200)
    drug_code: Optional[str]=None
    requested_quantity: Union[int, float] = Field(...)
    approved_quantity: Optional[Union[int, float]]=None
    dispatched_quantity: Optional[Union[int, float]]=None
    received_quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDrugIndentItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    indent_request_id: Union[int, float] = Field(...)
    drug_inventory_id: Union[int, float] = Field(...)
    drug_name: str = Field(..., max_length=200)
    drug_code: Optional[str]=None
    requested_quantity: Union[int, float] = Field(...)
    approved_quantity: Optional[Union[int, float]]=None
    dispatched_quantity: Optional[Union[int, float]]=None
    received_quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHealthSchemesId(BaseModel):
    id: str = Field(..., max_length=100)
    scheme_code: str = Field(..., max_length=50)
    scheme_name: str = Field(..., max_length=200)
    scheme_type: Optional[str]=None
    description: Optional[str]=None
    benefit_limit_amount: Optional[Any]=None
    validity_months: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBeds(BaseModel):
    ward_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    bed_number: str = Field(..., max_length=20)
    status: Optional[str]=None
    current_patient_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAmbulances(BaseModel):
    facility_id: Union[int, float] = Field(...)
    vehicle_number: str = Field(..., max_length=30)
    vehicle_type: Optional[str]=None
    driver_staff_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    gps_lat: Optional[Any]=None
    gps_lng: Optional[Any]=None
    last_location_updated_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStaffAttendance(BaseModel):
    staff_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    attendance_date: str = Field(..., max_length=100)
    check_in_dt: Optional[str]=None
    check_out_dt: Optional[str]=None
    status: Optional[str]=None
    remarks: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStaffAttendanceId(BaseModel):
    id: str = Field(..., max_length=100)
    staff_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    attendance_date: str = Field(..., max_length=100)
    check_in_dt: Optional[str]=None
    check_out_dt: Optional[str]=None
    status: Optional[str]=None
    remarks: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPrescriptionItems(BaseModel):
    prescription_id: Union[int, float] = Field(...)
    drug_inventory_id: Optional[Union[int, float]]=None
    drug_name: str = Field(..., max_length=200)
    drug_code: Optional[str]=None
    dosage: Optional[str]=None
    frequency: Optional[str]=None
    duration_days: Optional[Union[int, float]]=None
    quantity_prescribed: Union[int, float] = Field(...)
    quantity_dispensed: Optional[Union[int, float]]=None
    is_scheme_covered: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPrescriptionItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    prescription_id: Union[int, float] = Field(...)
    drug_inventory_id: Optional[Union[int, float]]=None
    drug_name: str = Field(..., max_length=200)
    drug_code: Optional[str]=None
    dosage: Optional[str]=None
    frequency: Optional[str]=None
    duration_days: Optional[Union[int, float]]=None
    quantity_prescribed: Union[int, float] = Field(...)
    quantity_dispensed: Optional[Union[int, float]]=None
    is_scheme_covered: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostScheduledReports(BaseModel):
    template_id: Union[int, float] = Field(...)
    created_by_user_id: Union[int, float] = Field(...)
    frequency: str = Field(..., max_length=20)
    next_run_dt: Optional[str]=None
    last_run_dt: Optional[str]=None
    delivery_emails: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserFacilityAccess(BaseModel):
    user_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    access_level: Optional[str]=None
    granted_by_user_id: Optional[Union[int, float]]=None
    granted_dt: Optional[str]=None
    revoked_dt: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBedsId(BaseModel):
    id: str = Field(..., max_length=100)
    ward_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    bed_number: str = Field(..., max_length=20)
    status: Optional[str]=None
    current_patient_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSchemeClaims(BaseModel):
    enrollment_id: Union[int, float] = Field(...)
    patient_id: Union[int, float] = Field(...)
    visit_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    claim_reference_number: Optional[str]=None
    claim_amount: Any = Field(...)
    approved_amount: Optional[Any]=None
    status: Optional[str]=None
    pre_auth_code: Optional[str]=None
    pre_auth_dt: Optional[str]=None
    submitted_dt: Optional[str]=None
    approved_dt: Optional[str]=None
    rejection_reason: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSchemeClaimsId(BaseModel):
    id: str = Field(..., max_length=100)
    enrollment_id: Union[int, float] = Field(...)
    patient_id: Union[int, float] = Field(...)
    visit_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    claim_reference_number: Optional[str]=None
    claim_amount: Any = Field(...)
    approved_amount: Optional[Any]=None
    status: Optional[str]=None
    pre_auth_code: Optional[str]=None
    pre_auth_dt: Optional[str]=None
    submitted_dt: Optional[str]=None
    approved_dt: Optional[str]=None
    rejection_reason: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostIpdAdmissions(BaseModel):
    visit_id: Union[int, float] = Field(...)
    patient_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    ward_id: Union[int, float] = Field(...)
    bed_id: Union[int, float] = Field(...)
    attending_doctor_id: Optional[Union[int, float]]=None
    admission_diagnosis: Optional[str]=None
    scheme_authorization_code: Optional[str]=None
    admission_dt: str = Field(..., max_length=100)
    expected_discharge_dt: Optional[str]=None
    actual_discharge_dt: Optional[str]=None
    discharge_summary: Optional[str]=None
    total_bill_amount: Optional[Any]=None
    scheme_deduction_amount: Optional[Any]=None
    net_payable_amount: Optional[Any]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutIpdAdmissionsId(BaseModel):
    id: str = Field(..., max_length=100)
    visit_id: Union[int, float] = Field(...)
    patient_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    ward_id: Union[int, float] = Field(...)
    bed_id: Union[int, float] = Field(...)
    attending_doctor_id: Optional[Union[int, float]]=None
    admission_diagnosis: Optional[str]=None
    scheme_authorization_code: Optional[str]=None
    admission_dt: str = Field(..., max_length=100)
    expected_discharge_dt: Optional[str]=None
    actual_discharge_dt: Optional[str]=None
    discharge_summary: Optional[str]=None
    total_bill_amount: Optional[Any]=None
    scheme_deduction_amount: Optional[Any]=None
    net_payable_amount: Optional[Any]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAmbulancesId(BaseModel):
    id: str = Field(..., max_length=100)
    facility_id: Union[int, float] = Field(...)
    vehicle_number: str = Field(..., max_length=30)
    vehicle_type: Optional[str]=None
    driver_staff_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    gps_lat: Optional[Any]=None
    gps_lng: Optional[Any]=None
    last_location_updated_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDrugInventory(BaseModel):
    facility_id: Union[int, float] = Field(...)
    drug_name: str = Field(..., max_length=200)
    drug_code: Optional[str]=None
    batch_number: Optional[str]=None
    quantity_available: Union[int, float] = Field(...)
    minimum_threshold: Optional[Union[int, float]]=None
    unit_of_measure: Optional[str]=None
    scheme_category: Optional[str]=None
    expiry_date: Optional[str]=None
    last_restocked_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDrugInventoryId(BaseModel):
    id: str = Field(..., max_length=100)
    facility_id: Union[int, float] = Field(...)
    drug_name: str = Field(..., max_length=200)
    drug_code: Optional[str]=None
    batch_number: Optional[str]=None
    quantity_available: Union[int, float] = Field(...)
    minimum_threshold: Optional[Union[int, float]]=None
    unit_of_measure: Optional[str]=None
    scheme_category: Optional[str]=None
    expiry_date: Optional[str]=None
    last_restocked_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAuditLogs(BaseModel):
    user_id: Union[int, float] = Field(...)
    facility_id: Optional[Union[int, float]]=None
    action: str = Field(..., max_length=100)
    table_name: str = Field(..., max_length=100)
    record_id: Optional[Union[int, float]]=None
    old_values: Optional[str]=None
    new_values: Optional[str]=None
    ip_address: Optional[str]=None
    user_agent: Optional[str]=None
    action_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAuditLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    facility_id: Optional[Union[int, float]]=None
    action: str = Field(..., max_length=100)
    table_name: str = Field(..., max_length=100)
    record_id: Optional[Union[int, float]]=None
    old_values: Optional[str]=None
    new_values: Optional[str]=None
    ip_address: Optional[str]=None
    user_agent: Optional[str]=None
    action_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPatients(BaseModel):
    aadhaar_number: Optional[str]=None
    jan_aadhaar_id: Optional[str]=None
    full_name: str = Field(..., max_length=150)
    dob: Optional[str]=None
    gender: Optional[str]=None
    mobile: Optional[str]=None
    village: Optional[str]=None
    block: Optional[str]=None
    district: Optional[str]=None
    facility_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPatientsId(BaseModel):
    id: str = Field(..., max_length=100)
    aadhaar_number: Optional[str]=None
    jan_aadhaar_id: Optional[str]=None
    full_name: str = Field(..., max_length=150)
    dob: Optional[str]=None
    gender: Optional[str]=None
    mobile: Optional[str]=None
    village: Optional[str]=None
    block: Optional[str]=None
    district: Optional[str]=None
    facility_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOpdTokens(BaseModel):
    visit_id: Union[int, float] = Field(...)
    patient_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    token_number: str = Field(..., max_length=20)
    department: Optional[str]=None
    doctor_id: Optional[Union[int, float]]=None
    priority_flag: Optional[str]=None
    status: Optional[str]=None
    estimated_wait_minutes: Optional[Union[int, float]]=None
    sms_sent: Optional[Union[int, float]]=None
    token_issued_dt: Optional[str]=None
    called_dt: Optional[str]=None
    completed_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOpdTokensId(BaseModel):
    id: str = Field(..., max_length=100)
    visit_id: Union[int, float] = Field(...)
    patient_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    token_number: str = Field(..., max_length=20)
    department: Optional[str]=None
    doctor_id: Optional[Union[int, float]]=None
    priority_flag: Optional[str]=None
    status: Optional[str]=None
    estimated_wait_minutes: Optional[Union[int, float]]=None
    sms_sent: Optional[Union[int, float]]=None
    token_issued_dt: Optional[str]=None
    called_dt: Optional[str]=None
    completed_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFacilities(BaseModel):
    facility_name: str = Field(..., max_length=200)
    facility_type: str = Field(..., max_length=20)
    district: str = Field(..., max_length=100)
    block: Optional[str]=None
    contact: Optional[str]=None
    bed_capacity: Optional[Union[int, float]]=None
    active_staff_count: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFacilitiesId(BaseModel):
    id: str = Field(..., max_length=100)
    facility_name: str = Field(..., max_length=200)
    facility_type: str = Field(..., max_length=20)
    district: str = Field(..., max_length=100)
    block: Optional[str]=None
    contact: Optional[str]=None
    bed_capacity: Optional[Union[int, float]]=None
    active_staff_count: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMaintenanceRequests(BaseModel):
    equipment_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    reported_by_user_id: Union[int, float] = Field(...)
    issue_description: str = Field(..., max_length=100)
    priority: Optional[str]=None
    status: Optional[str]=None
    resolved_by_user_id: Optional[Union[int, float]]=None
    reported_dt: Optional[str]=None
    resolved_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMaintenanceRequestsId(BaseModel):
    id: str = Field(..., max_length=100)
    equipment_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    reported_by_user_id: Union[int, float] = Field(...)
    issue_description: str = Field(..., max_length=100)
    priority: Optional[str]=None
    status: Optional[str]=None
    resolved_by_user_id: Optional[Union[int, float]]=None
    reported_dt: Optional[str]=None
    resolved_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFacilitySchemes(BaseModel):
    facility_id: Union[int, float] = Field(...)
    scheme_id: Union[int, float] = Field(...)
    empanelment_date: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFacilitySchemesId(BaseModel):
    id: str = Field(..., max_length=100)
    facility_id: Union[int, float] = Field(...)
    scheme_id: Union[int, float] = Field(...)
    empanelment_date: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDutySchedulesId(BaseModel):
    id: str = Field(..., max_length=100)
    staff_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    schedule_date: str = Field(..., max_length=100)
    shift: Optional[str]=None
    department: Optional[str]=None
    notes: Optional[str]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLabTests(BaseModel):
    visit_id: Union[int, float] = Field(...)
    patient_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    ordered_by_doctor_id: Optional[Union[int, float]]=None
    test_name: str = Field(..., max_length=200)
    test_code: Optional[str]=None
    status: Optional[str]=None
    result_value: Optional[str]=None
    result_unit: Optional[str]=None
    reference_range: Optional[str]=None
    is_abnormal: Optional[Union[int, float]]=None
    ordered_dt: Optional[str]=None
    resulted_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLabTestsId(BaseModel):
    id: str = Field(..., max_length=100)
    visit_id: Union[int, float] = Field(...)
    patient_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    ordered_by_doctor_id: Optional[Union[int, float]]=None
    test_name: str = Field(..., max_length=200)
    test_code: Optional[str]=None
    status: Optional[str]=None
    result_value: Optional[str]=None
    result_unit: Optional[str]=None
    reference_range: Optional[str]=None
    is_abnormal: Optional[Union[int, float]]=None
    ordered_dt: Optional[str]=None
    resulted_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStaffMembers(BaseModel):
    user_id: Optional[Union[int, float]]=None
    facility_id: Union[int, float] = Field(...)
    employee_code: Optional[str]=None
    full_name: str = Field(..., max_length=150)
    designation: Optional[str]=None
    department: Optional[str]=None
    specialization: Optional[str]=None
    mobile: Optional[str]=None
    email: Optional[str]=None
    date_of_joining: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStaffMembersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    facility_id: Union[int, float] = Field(...)
    employee_code: Optional[str]=None
    full_name: str = Field(..., max_length=150)
    designation: Optional[str]=None
    department: Optional[str]=None
    specialization: Optional[str]=None
    mobile: Optional[str]=None
    email: Optional[str]=None
    date_of_joining: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSchemeEnrollments(BaseModel):
    patient_id: Union[int, float] = Field(...)
    scheme_id: Union[int, float] = Field(...)
    enrollment_number: Optional[str]=None
    enrollment_date: str = Field(..., max_length=100)
    expiry_date: Optional[str]=None
    benefit_limit: Optional[Any]=None
    utilized_amount: Optional[Any]=None
    claim_status: Optional[str]=None
    verified_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSchemeEnrollmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    patient_id: Union[int, float] = Field(...)
    scheme_id: Union[int, float] = Field(...)
    enrollment_number: Optional[str]=None
    enrollment_date: str = Field(..., max_length=100)
    expiry_date: Optional[str]=None
    benefit_limit: Optional[Any]=None
    utilized_amount: Optional[Any]=None
    claim_status: Optional[str]=None
    verified_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReportTemplates(BaseModel):
    template_name: str = Field(..., max_length=200)
    report_type: Optional[str]=None
    description: Optional[str]=None
    query_config: Optional[str]=None
    is_system_template: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReportTemplatesId(BaseModel):
    id: str = Field(..., max_length=100)
    template_name: str = Field(..., max_length=200)
    report_type: Optional[str]=None
    description: Optional[str]=None
    query_config: Optional[str]=None
    is_system_template: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVisits(BaseModel):
    patient_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    visit_type: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    attending_doctor_id: Optional[Union[int, float]]=None
    department: Optional[str]=None
    chief_complaint: Optional[str]=None
    diagnosis_notes: Optional[str]=None
    referral_facility_id: Optional[Union[int, float]]=None
    visit_date_dt: Optional[str]=None
    discharge_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVisitsId(BaseModel):
    id: str = Field(..., max_length=100)
    patient_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    visit_type: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    attending_doctor_id: Optional[Union[int, float]]=None
    department: Optional[str]=None
    chief_complaint: Optional[str]=None
    diagnosis_notes: Optional[str]=None
    referral_facility_id: Optional[Union[int, float]]=None
    visit_date_dt: Optional[str]=None
    discharge_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWards(BaseModel):
    facility_id: Union[int, float] = Field(...)
    ward_name: str = Field(..., max_length=100)
    ward_type: Optional[str]=None
    total_beds: Union[int, float] = Field(...)
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWardsId(BaseModel):
    id: str = Field(..., max_length=100)
    facility_id: Union[int, float] = Field(...)
    ward_name: str = Field(..., max_length=100)
    ward_type: Optional[str]=None
    total_beds: Union[int, float] = Field(...)
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutScheduledReportsId(BaseModel):
    id: str = Field(..., max_length=100)
    template_id: Union[int, float] = Field(...)
    created_by_user_id: Union[int, float] = Field(...)
    frequency: str = Field(..., max_length=20)
    next_run_dt: Optional[str]=None
    last_run_dt: Optional[str]=None
    delivery_emails: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserFacilityAccessId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    facility_id: Union[int, float] = Field(...)
    access_level: Optional[str]=None
    granted_by_user_id: Optional[Union[int, float]]=None
    granted_dt: Optional[str]=None
    revoked_dt: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetLeaveRequestsIdQueryParams(BaseModel):
    """Query parameter validation for get_leave_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaveRequestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_leave_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVisitsIdQueryParams(BaseModel):
    """Query parameter validation for get_visits_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDrugIndentRequestsIdQueryParams(BaseModel):
    """Query parameter validation for get_drug_indent_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDrugIndentRequestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_drug_indent_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPrescriptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_prescriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEquipmentInventoryIdQueryParams(BaseModel):
    """Query parameter validation for get_equipment_inventory_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePrescriptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_prescriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetImmunizationRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_immunization_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteImmunizationRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_immunization_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEquipmentInventoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_equipment_inventory_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHealthSchemesIdQueryParams(BaseModel):
    """Query parameter validation for get_health_schemes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStaffAttendanceIdQueryParams(BaseModel):
    """Query parameter validation for get_staff_attendance_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDrugIndentItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_drug_indent_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDrugIndentItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_drug_indent_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHealthSchemesIdQueryParams(BaseModel):
    """Query parameter validation for delete_health_schemes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPrescriptionItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_prescription_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBedsIdQueryParams(BaseModel):
    """Query parameter validation for get_beds_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAmbulancesIdQueryParams(BaseModel):
    """Query parameter validation for get_ambulances_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetIpdAdmissionsIdQueryParams(BaseModel):
    """Query parameter validation for get_ipd_admissions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePrescriptionItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_prescription_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStaffAttendanceIdQueryParams(BaseModel):
    """Query parameter validation for delete_staff_attendance_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetScheduledReportsIdQueryParams(BaseModel):
    """Query parameter validation for get_scheduled_reports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBedsIdQueryParams(BaseModel):
    """Query parameter validation for delete_beds_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSchemeClaimsIdQueryParams(BaseModel):
    """Query parameter validation for get_scheme_claims_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSchemeClaimsIdQueryParams(BaseModel):
    """Query parameter validation for delete_scheme_claims_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteIpdAdmissionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ipd_admissions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPatientsIdQueryParams(BaseModel):
    """Query parameter validation for get_patients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAmbulancesIdQueryParams(BaseModel):
    """Query parameter validation for delete_ambulances_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDrugInventoryIdQueryParams(BaseModel):
    """Query parameter validation for get_drug_inventory_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDrugInventoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_drug_inventory_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePatientsIdQueryParams(BaseModel):
    """Query parameter validation for delete_patients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOpdTokensIdQueryParams(BaseModel):
    """Query parameter validation for get_opd_tokens_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOpdTokensIdQueryParams(BaseModel):
    """Query parameter validation for delete_opd_tokens_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDutySchedulesIdQueryParams(BaseModel):
    """Query parameter validation for get_duty_schedules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFacilitiesIdQueryParams(BaseModel):
    """Query parameter validation for get_facilities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFacilitiesIdQueryParams(BaseModel):
    """Query parameter validation for delete_facilities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMaintenanceRequestsIdQueryParams(BaseModel):
    """Query parameter validation for get_maintenance_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMaintenanceRequestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_maintenance_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFacilitySchemesIdQueryParams(BaseModel):
    """Query parameter validation for get_facility_schemes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFacilitySchemesIdQueryParams(BaseModel):
    """Query parameter validation for delete_facility_schemes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDutySchedulesIdQueryParams(BaseModel):
    """Query parameter validation for delete_duty_schedules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLabTestsIdQueryParams(BaseModel):
    """Query parameter validation for get_lab_tests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLabTestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_lab_tests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStaffMembersIdQueryParams(BaseModel):
    """Query parameter validation for get_staff_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStaffMembersIdQueryParams(BaseModel):
    """Query parameter validation for delete_staff_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSchemeEnrollmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_scheme_enrollments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSchemeEnrollmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_scheme_enrollments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReportTemplatesIdQueryParams(BaseModel):
    """Query parameter validation for get_report_templates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWardsIdQueryParams(BaseModel):
    """Query parameter validation for get_wards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReportTemplatesIdQueryParams(BaseModel):
    """Query parameter validation for delete_report_templates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVisitsIdQueryParams(BaseModel):
    """Query parameter validation for delete_visits_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWardsIdQueryParams(BaseModel):
    """Query parameter validation for delete_wards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteScheduledReportsIdQueryParams(BaseModel):
    """Query parameter validation for delete_scheduled_reports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserFacilityAccessIdQueryParams(BaseModel):
    """Query parameter validation for get_user_facility_access_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserFacilityAccessIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_facility_access_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
