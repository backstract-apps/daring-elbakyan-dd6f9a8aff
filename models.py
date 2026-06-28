from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Ambulances(Base):
    __tablename__ = "ambulances"

    id = Column(Integer, primary_key=True, autoincrement=True)
    facility_id = Column(Integer)
    vehicle_number = Column(String)
    vehicle_type = Column(String, nullable=True)
    driver_staff_id = Column(Integer, nullable=True)
    status = Column(String, nullable=True)
    gps_lat = Column(Float, nullable=True)
    gps_lng = Column(Float, nullable=True)
    last_location_updated_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AuditLogs(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    facility_id = Column(Integer, nullable=True)
    action = Column(String)
    table_name = Column(String)
    record_id = Column(Integer, nullable=True)
    old_values = Column(String, nullable=True)
    new_values = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    action_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Beds(Base):
    __tablename__ = "beds"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ward_id = Column(Integer)
    facility_id = Column(Integer)
    bed_number = Column(String)
    status = Column(String, nullable=True)
    current_patient_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DrugIndentItems(Base):
    __tablename__ = "drug_indent_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    indent_request_id = Column(Integer)
    drug_inventory_id = Column(Integer)
    drug_name = Column(String)
    drug_code = Column(String, nullable=True)
    requested_quantity = Column(Integer)
    approved_quantity = Column(Integer, nullable=True)
    dispatched_quantity = Column(Integer, nullable=True)
    received_quantity = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DrugIndentRequests(Base):
    __tablename__ = "drug_indent_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    facility_id = Column(Integer)
    requested_by_user_id = Column(Integer)
    approved_by_user_id = Column(Integer, nullable=True)
    district_store_user_id = Column(Integer, nullable=True)
    status = Column(String, nullable=True)
    total_items = Column(Integer, nullable=True)
    notes = Column(String, nullable=True)
    requested_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    approved_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    dispatched_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    received_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DrugInventory(Base):
    __tablename__ = "drug_inventory"

    id = Column(Integer, primary_key=True, autoincrement=True)
    facility_id = Column(Integer)
    drug_name = Column(String)
    drug_code = Column(String, nullable=True)
    batch_number = Column(String, nullable=True)
    quantity_available = Column(Integer)
    minimum_threshold = Column(Integer, nullable=True)
    unit_of_measure = Column(String, nullable=True)
    scheme_category = Column(String, nullable=True)
    expiry_date = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    last_restocked_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DutySchedules(Base):
    __tablename__ = "duty_schedules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    staff_id = Column(Integer)
    facility_id = Column(Integer)
    schedule_date = Column(DateTime, server_default=text_sql("now()"))
    shift = Column(String, nullable=True)
    department = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    created_by_user_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class EquipmentInventory(Base):
    __tablename__ = "equipment_inventory"

    id = Column(Integer, primary_key=True, autoincrement=True)
    facility_id = Column(Integer)
    equipment_name = Column(String)
    equipment_code = Column(String, nullable=True)
    category = Column(String, nullable=True)
    serial_number = Column(String, nullable=True)
    purchase_date = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    warranty_expiry_date = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    status = Column(String, nullable=True)
    last_maintenance_date = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    next_maintenance_date = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Facilities(Base):
    __tablename__ = "facilities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    facility_name = Column(String)
    facility_type = Column(String)
    district = Column(String)
    block = Column(String, nullable=True)
    contact = Column(String, nullable=True)
    bed_capacity = Column(Integer, nullable=True)
    active_staff_count = Column(Integer, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FacilitySchemes(Base):
    __tablename__ = "facility_schemes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    facility_id = Column(Integer)
    scheme_id = Column(Integer)
    empanelment_date = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class HealthSchemes(Base):
    __tablename__ = "health_schemes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    scheme_code = Column(String)
    scheme_name = Column(String)
    scheme_type = Column(String, nullable=True)
    description = Column(String, nullable=True)
    benefit_limit_amount = Column(Float, nullable=True)
    validity_months = Column(Integer, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ImmunizationRecords(Base):
    __tablename__ = "immunization_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(Integer)
    facility_id = Column(Integer)
    administered_by_staff_id = Column(Integer, nullable=True)
    vaccine_name = Column(String)
    vaccine_code = Column(String, nullable=True)
    dose_number = Column(Integer, nullable=True)
    administered_date = Column(DateTime, server_default=text_sql("now()"))
    next_due_date = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    batch_number = Column(String, nullable=True)
    site = Column(String, nullable=True)
    adverse_reaction_notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class IpdAdmissions(Base):
    __tablename__ = "ipd_admissions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    visit_id = Column(Integer)
    patient_id = Column(Integer)
    facility_id = Column(Integer)
    ward_id = Column(Integer)
    bed_id = Column(Integer)
    attending_doctor_id = Column(Integer, nullable=True)
    admission_diagnosis = Column(String, nullable=True)
    scheme_authorization_code = Column(String, nullable=True)
    admission_dt = Column(DateTime, server_default=text_sql("now()"))
    expected_discharge_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    actual_discharge_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    discharge_summary = Column(String, nullable=True)
    total_bill_amount = Column(Float, nullable=True)
    scheme_deduction_amount = Column(Float, nullable=True)
    net_payable_amount = Column(Float, nullable=True)
    status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LabTests(Base):
    __tablename__ = "lab_tests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    visit_id = Column(Integer)
    patient_id = Column(Integer)
    facility_id = Column(Integer)
    ordered_by_doctor_id = Column(Integer, nullable=True)
    test_name = Column(String)
    test_code = Column(String, nullable=True)
    status = Column(String, nullable=True)
    result_value = Column(String, nullable=True)
    result_unit = Column(String, nullable=True)
    reference_range = Column(String, nullable=True)
    is_abnormal = Column(Integer, nullable=True)
    ordered_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    resulted_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LeaveRequests(Base):
    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    staff_id = Column(Integer)
    leave_type = Column(String, nullable=True)
    from_date = Column(DateTime, server_default=text_sql("now()"))
    to_date = Column(DateTime, server_default=text_sql("now()"))
    total_days = Column(Integer, nullable=True)
    reason = Column(String, nullable=True)
    status = Column(String, nullable=True)
    approved_by_user_id = Column(Integer, nullable=True)
    applied_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    approved_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MaintenanceRequests(Base):
    __tablename__ = "maintenance_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    equipment_id = Column(Integer)
    facility_id = Column(Integer)
    reported_by_user_id = Column(Integer)
    issue_description = Column(String)
    priority = Column(String, nullable=True)
    status = Column(String, nullable=True)
    resolved_by_user_id = Column(Integer, nullable=True)
    reported_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    resolved_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OpdTokens(Base):
    __tablename__ = "opd_tokens"

    id = Column(Integer, primary_key=True, autoincrement=True)
    visit_id = Column(Integer)
    patient_id = Column(Integer)
    facility_id = Column(Integer)
    token_number = Column(String)
    department = Column(String, nullable=True)
    doctor_id = Column(Integer, nullable=True)
    priority_flag = Column(String, nullable=True)
    status = Column(String, nullable=True)
    estimated_wait_minutes = Column(Integer, nullable=True)
    sms_sent = Column(Integer, nullable=True)
    token_issued_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    called_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Patients(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    aadhaar_number = Column(String, nullable=True)
    jan_aadhaar_id = Column(String, nullable=True)
    full_name = Column(String)
    dob = Column(String, nullable=True)
    gender = Column(String, nullable=True)
    mobile = Column(String, nullable=True)
    village = Column(String, nullable=True)
    block = Column(String, nullable=True)
    district = Column(String, nullable=True)
    facility_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PrescriptionItems(Base):
    __tablename__ = "prescription_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    prescription_id = Column(Integer)
    drug_inventory_id = Column(Integer, nullable=True)
    drug_name = Column(String)
    drug_code = Column(String, nullable=True)
    dosage = Column(String, nullable=True)
    frequency = Column(String, nullable=True)
    duration_days = Column(Integer, nullable=True)
    quantity_prescribed = Column(Integer)
    quantity_dispensed = Column(Integer, nullable=True)
    is_scheme_covered = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Prescriptions(Base):
    __tablename__ = "prescriptions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    visit_id = Column(Integer)
    patient_id = Column(Integer)
    prescribed_by_doctor_id = Column(Integer, nullable=True)
    facility_id = Column(Integer)
    status = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    prescribed_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    dispensed_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ReportTemplates(Base):
    __tablename__ = "report_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    template_name = Column(String)
    report_type = Column(String, nullable=True)
    description = Column(String, nullable=True)
    query_config = Column(String, nullable=True)
    is_system_template = Column(Integer, nullable=True)
    created_by_user_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ScheduledReports(Base):
    __tablename__ = "scheduled_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    template_id = Column(Integer)
    created_by_user_id = Column(Integer)
    frequency = Column(String)
    next_run_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    last_run_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    delivery_emails = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SchemeClaims(Base):
    __tablename__ = "scheme_claims"

    id = Column(Integer, primary_key=True, autoincrement=True)
    enrollment_id = Column(Integer)
    patient_id = Column(Integer)
    visit_id = Column(Integer)
    facility_id = Column(Integer)
    claim_reference_number = Column(String, nullable=True)
    claim_amount = Column(Float)
    approved_amount = Column(Float, nullable=True)
    status = Column(String, nullable=True)
    pre_auth_code = Column(String, nullable=True)
    pre_auth_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    submitted_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    approved_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    rejection_reason = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SchemeEnrollments(Base):
    __tablename__ = "scheme_enrollments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(Integer)
    scheme_id = Column(Integer)
    enrollment_number = Column(String, nullable=True)
    enrollment_date = Column(DateTime, server_default=text_sql("now()"))
    expiry_date = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    benefit_limit = Column(Float, nullable=True)
    utilized_amount = Column(Float, nullable=True)
    claim_status = Column(String, nullable=True)
    verified_by_user_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StaffAttendance(Base):
    __tablename__ = "staff_attendance"

    id = Column(Integer, primary_key=True, autoincrement=True)
    staff_id = Column(Integer)
    facility_id = Column(Integer)
    attendance_date = Column(DateTime, server_default=text_sql("now()"))
    check_in_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    check_out_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    status = Column(String, nullable=True)
    remarks = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StaffMembers(Base):
    __tablename__ = "staff_members"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    facility_id = Column(Integer)
    employee_code = Column(String, nullable=True)
    full_name = Column(String)
    designation = Column(String, nullable=True)
    department = Column(String, nullable=True)
    specialization = Column(String, nullable=True)
    mobile = Column(String, nullable=True)
    email = Column(String, nullable=True)
    date_of_joining = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserFacilityAccess(Base):
    __tablename__ = "user_facility_access"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    facility_id = Column(Integer)
    access_level = Column(String, nullable=True)
    granted_by_user_id = Column(Integer, nullable=True)
    granted_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    revoked_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Visits(Base):
    __tablename__ = "visits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(Integer)
    facility_id = Column(Integer)
    visit_type = Column(String)
    status = Column(String)
    attending_doctor_id = Column(Integer, nullable=True)
    department = Column(String, nullable=True)
    chief_complaint = Column(String, nullable=True)
    diagnosis_notes = Column(String, nullable=True)
    referral_facility_id = Column(Integer, nullable=True)
    visit_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    discharge_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Wards(Base):
    __tablename__ = "wards"

    id = Column(Integer, primary_key=True, autoincrement=True)
    facility_id = Column(Integer)
    ward_name = Column(String)
    ward_type = Column(String, nullable=True)
    total_beds = Column(Integer)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


