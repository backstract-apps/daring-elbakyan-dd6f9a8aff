from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_leave_requests(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaveRequests)

    leave_requests_all = query.all()
    leave_requests_all = (
        [new_data.to_dict() for new_data in leave_requests_all]
        if leave_requests_all
        else leave_requests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_all": leave_requests_all},
    }
    return res


async def get_drug_indent_requests(
    request: Request,
    db: Session,
):

    query = db.query(models.DrugIndentRequests)

    drug_indent_requests_all = query.all()
    drug_indent_requests_all = (
        [new_data.to_dict() for new_data in drug_indent_requests_all]
        if drug_indent_requests_all
        else drug_indent_requests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drug_indent_requests_all": drug_indent_requests_all},
    }
    return res


async def get_leave_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))

    leave_requests_one = query.first()

    leave_requests_one = (
        (
            leave_requests_one.to_dict()
            if hasattr(leave_requests_one, "to_dict")
            else vars(leave_requests_one)
        )
        if leave_requests_one
        else leave_requests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_one": leave_requests_one},
    }
    return res


async def post_leave_requests(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaveRequests,
):
    staff_id: Union[int, float] = raw_data.staff_id
    leave_type: str = raw_data.leave_type
    from_date: str = convert_to_datetime(raw_data.from_date)
    to_date: str = convert_to_datetime(raw_data.to_date)
    total_days: Union[int, float] = raw_data.total_days
    reason: str = raw_data.reason
    status: str = raw_data.status
    approved_by_user_id: Union[int, float] = raw_data.approved_by_user_id
    applied_dt: str = convert_to_datetime(raw_data.applied_dt)
    approved_dt: str = convert_to_datetime(raw_data.approved_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "reason": reason,
        "status": status,
        "to_date": to_date,
        "staff_id": staff_id,
        "from_date": from_date,
        "applied_dt": applied_dt,
        "leave_type": leave_type,
        "total_days": total_days,
        "approved_dt": approved_dt,
        "created_at_dt": created_at_dt,
        "approved_by_user_id": approved_by_user_id,
    }
    new_leave_requests = models.LeaveRequests(**record_to_be_added)
    db.add(new_leave_requests)
    db.commit()
    db.refresh(new_leave_requests)
    leave_requests_inserted_record = new_leave_requests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_inserted_record": leave_requests_inserted_record},
    }
    return res


async def put_leave_requests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaveRequestsId,
):
    id: str = raw_data.id
    staff_id: Union[int, float] = raw_data.staff_id
    leave_type: str = raw_data.leave_type
    from_date: str = convert_to_datetime(raw_data.from_date)
    to_date: str = convert_to_datetime(raw_data.to_date)
    total_days: Union[int, float] = raw_data.total_days
    reason: str = raw_data.reason
    status: str = raw_data.status
    approved_by_user_id: Union[int, float] = raw_data.approved_by_user_id
    applied_dt: str = convert_to_datetime(raw_data.applied_dt)
    approved_dt: str = convert_to_datetime(raw_data.approved_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))
    leave_requests_edited_record = query.first()

    if leave_requests_edited_record:
        for key, value in {
            "id": id,
            "reason": reason,
            "status": status,
            "to_date": to_date,
            "staff_id": staff_id,
            "from_date": from_date,
            "applied_dt": applied_dt,
            "leave_type": leave_type,
            "total_days": total_days,
            "approved_dt": approved_dt,
            "created_at_dt": created_at_dt,
            "approved_by_user_id": approved_by_user_id,
        }.items():
            setattr(leave_requests_edited_record, key, value)

        db.commit()

        db.refresh(leave_requests_edited_record)

        leave_requests_edited_record = (
            leave_requests_edited_record.to_dict()
            if hasattr(leave_requests_edited_record, "to_dict")
            else vars(leave_requests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_edited_record": leave_requests_edited_record},
    }
    return res


async def delete_leave_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leave_requests_deleted = record_to_delete.to_dict()
    else:
        leave_requests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_deleted": leave_requests_deleted},
    }
    return res


async def get_visits(
    request: Request,
    db: Session,
):

    query = db.query(models.Visits)

    visits_all = query.all()
    visits_all = (
        [new_data.to_dict() for new_data in visits_all] if visits_all else visits_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"visits_all": visits_all},
    }
    return res


async def get_visits_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Visits)
    query = query.filter(and_(models.Visits.id == id))

    visits_one = query.first()

    visits_one = (
        (visits_one.to_dict() if hasattr(visits_one, "to_dict") else vars(visits_one))
        if visits_one
        else visits_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"visits_one": visits_one},
    }
    return res


async def get_drug_indent_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DrugIndentRequests)
    query = query.filter(and_(models.DrugIndentRequests.id == id))

    drug_indent_requests_one = query.first()

    drug_indent_requests_one = (
        (
            drug_indent_requests_one.to_dict()
            if hasattr(drug_indent_requests_one, "to_dict")
            else vars(drug_indent_requests_one)
        )
        if drug_indent_requests_one
        else drug_indent_requests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drug_indent_requests_one": drug_indent_requests_one},
    }
    return res


async def post_drug_indent_requests(
    request: Request,
    db: Session,
    raw_data: schemas.PostDrugIndentRequests,
):
    facility_id: Union[int, float] = raw_data.facility_id
    requested_by_user_id: Union[int, float] = raw_data.requested_by_user_id
    approved_by_user_id: Union[int, float] = raw_data.approved_by_user_id
    district_store_user_id: Union[int, float] = raw_data.district_store_user_id
    status: str = raw_data.status
    total_items: Union[int, float] = raw_data.total_items
    notes: str = raw_data.notes
    requested_dt: str = convert_to_datetime(raw_data.requested_dt)
    approved_dt: str = convert_to_datetime(raw_data.approved_dt)
    dispatched_dt: str = convert_to_datetime(raw_data.dispatched_dt)
    received_dt: str = convert_to_datetime(raw_data.received_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "notes": notes,
        "status": status,
        "approved_dt": approved_dt,
        "facility_id": facility_id,
        "received_dt": received_dt,
        "total_items": total_items,
        "requested_dt": requested_dt,
        "created_at_dt": created_at_dt,
        "dispatched_dt": dispatched_dt,
        "updated_at_dt": updated_at_dt,
        "approved_by_user_id": approved_by_user_id,
        "requested_by_user_id": requested_by_user_id,
        "district_store_user_id": district_store_user_id,
    }
    new_drug_indent_requests = models.DrugIndentRequests(**record_to_be_added)
    db.add(new_drug_indent_requests)
    db.commit()
    db.refresh(new_drug_indent_requests)
    drug_indent_requests_inserted_record = new_drug_indent_requests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "drug_indent_requests_inserted_record": drug_indent_requests_inserted_record
        },
    }
    return res


async def put_drug_indent_requests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDrugIndentRequestsId,
):
    id: str = raw_data.id
    facility_id: Union[int, float] = raw_data.facility_id
    requested_by_user_id: Union[int, float] = raw_data.requested_by_user_id
    approved_by_user_id: Union[int, float] = raw_data.approved_by_user_id
    district_store_user_id: Union[int, float] = raw_data.district_store_user_id
    status: str = raw_data.status
    total_items: Union[int, float] = raw_data.total_items
    notes: str = raw_data.notes
    requested_dt: str = convert_to_datetime(raw_data.requested_dt)
    approved_dt: str = convert_to_datetime(raw_data.approved_dt)
    dispatched_dt: str = convert_to_datetime(raw_data.dispatched_dt)
    received_dt: str = convert_to_datetime(raw_data.received_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.DrugIndentRequests)
    query = query.filter(and_(models.DrugIndentRequests.id == id))
    drug_indent_requests_edited_record = query.first()

    if drug_indent_requests_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "status": status,
            "approved_dt": approved_dt,
            "facility_id": facility_id,
            "received_dt": received_dt,
            "total_items": total_items,
            "requested_dt": requested_dt,
            "created_at_dt": created_at_dt,
            "dispatched_dt": dispatched_dt,
            "updated_at_dt": updated_at_dt,
            "approved_by_user_id": approved_by_user_id,
            "requested_by_user_id": requested_by_user_id,
            "district_store_user_id": district_store_user_id,
        }.items():
            setattr(drug_indent_requests_edited_record, key, value)

        db.commit()

        db.refresh(drug_indent_requests_edited_record)

        drug_indent_requests_edited_record = (
            drug_indent_requests_edited_record.to_dict()
            if hasattr(drug_indent_requests_edited_record, "to_dict")
            else vars(drug_indent_requests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "drug_indent_requests_edited_record": drug_indent_requests_edited_record
        },
    }
    return res


async def delete_drug_indent_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DrugIndentRequests)
    query = query.filter(and_(models.DrugIndentRequests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        drug_indent_requests_deleted = record_to_delete.to_dict()
    else:
        drug_indent_requests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drug_indent_requests_deleted": drug_indent_requests_deleted},
    }
    return res


async def get_prescriptions(
    request: Request,
    db: Session,
):

    query = db.query(models.Prescriptions)

    prescriptions_all = query.all()
    prescriptions_all = (
        [new_data.to_dict() for new_data in prescriptions_all]
        if prescriptions_all
        else prescriptions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prescriptions_all": prescriptions_all},
    }
    return res


async def get_equipment_inventory(
    request: Request,
    db: Session,
):

    query = db.query(models.EquipmentInventory)

    equipment_inventory_all = query.all()
    equipment_inventory_all = (
        [new_data.to_dict() for new_data in equipment_inventory_all]
        if equipment_inventory_all
        else equipment_inventory_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"equipment_inventory_all": equipment_inventory_all},
    }
    return res


async def get_immunization_records(
    request: Request,
    db: Session,
):

    query = db.query(models.ImmunizationRecords)

    immunization_records_all = query.all()
    immunization_records_all = (
        [new_data.to_dict() for new_data in immunization_records_all]
        if immunization_records_all
        else immunization_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"immunization_records_all": immunization_records_all},
    }
    return res


async def get_prescriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Prescriptions)
    query = query.filter(and_(models.Prescriptions.id == id))

    prescriptions_one = query.first()

    prescriptions_one = (
        (
            prescriptions_one.to_dict()
            if hasattr(prescriptions_one, "to_dict")
            else vars(prescriptions_one)
        )
        if prescriptions_one
        else prescriptions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prescriptions_one": prescriptions_one},
    }
    return res


async def get_equipment_inventory_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EquipmentInventory)
    query = query.filter(and_(models.EquipmentInventory.id == id))

    equipment_inventory_one = query.first()

    equipment_inventory_one = (
        (
            equipment_inventory_one.to_dict()
            if hasattr(equipment_inventory_one, "to_dict")
            else vars(equipment_inventory_one)
        )
        if equipment_inventory_one
        else equipment_inventory_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"equipment_inventory_one": equipment_inventory_one},
    }
    return res


async def post_prescriptions(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrescriptions,
):
    visit_id: Union[int, float] = raw_data.visit_id
    patient_id: Union[int, float] = raw_data.patient_id
    prescribed_by_doctor_id: Union[int, float] = raw_data.prescribed_by_doctor_id
    facility_id: Union[int, float] = raw_data.facility_id
    status: str = raw_data.status
    notes: str = raw_data.notes
    prescribed_dt: str = convert_to_datetime(raw_data.prescribed_dt)
    dispensed_dt: str = convert_to_datetime(raw_data.dispensed_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "status": status,
        "visit_id": visit_id,
        "patient_id": patient_id,
        "facility_id": facility_id,
        "dispensed_dt": dispensed_dt,
        "created_at_dt": created_at_dt,
        "prescribed_dt": prescribed_dt,
        "prescribed_by_doctor_id": prescribed_by_doctor_id,
    }
    new_prescriptions = models.Prescriptions(**record_to_be_added)
    db.add(new_prescriptions)
    db.commit()
    db.refresh(new_prescriptions)
    prescriptions_inserted_record = new_prescriptions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prescriptions_inserted_record": prescriptions_inserted_record},
    }
    return res


async def put_prescriptions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPrescriptionsId,
):
    id: str = raw_data.id
    visit_id: Union[int, float] = raw_data.visit_id
    patient_id: Union[int, float] = raw_data.patient_id
    prescribed_by_doctor_id: Union[int, float] = raw_data.prescribed_by_doctor_id
    facility_id: Union[int, float] = raw_data.facility_id
    status: str = raw_data.status
    notes: str = raw_data.notes
    prescribed_dt: str = convert_to_datetime(raw_data.prescribed_dt)
    dispensed_dt: str = convert_to_datetime(raw_data.dispensed_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Prescriptions)
    query = query.filter(and_(models.Prescriptions.id == id))
    prescriptions_edited_record = query.first()

    if prescriptions_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "status": status,
            "visit_id": visit_id,
            "patient_id": patient_id,
            "facility_id": facility_id,
            "dispensed_dt": dispensed_dt,
            "created_at_dt": created_at_dt,
            "prescribed_dt": prescribed_dt,
            "prescribed_by_doctor_id": prescribed_by_doctor_id,
        }.items():
            setattr(prescriptions_edited_record, key, value)

        db.commit()

        db.refresh(prescriptions_edited_record)

        prescriptions_edited_record = (
            prescriptions_edited_record.to_dict()
            if hasattr(prescriptions_edited_record, "to_dict")
            else vars(prescriptions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prescriptions_edited_record": prescriptions_edited_record},
    }
    return res


async def delete_prescriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Prescriptions)
    query = query.filter(and_(models.Prescriptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        prescriptions_deleted = record_to_delete.to_dict()
    else:
        prescriptions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prescriptions_deleted": prescriptions_deleted},
    }
    return res


async def get_duty_schedules(
    request: Request,
    db: Session,
):

    query = db.query(models.DutySchedules)

    duty_schedules_all = query.all()
    duty_schedules_all = (
        [new_data.to_dict() for new_data in duty_schedules_all]
        if duty_schedules_all
        else duty_schedules_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"duty_schedules_all": duty_schedules_all},
    }
    return res


async def post_duty_schedules(
    request: Request,
    db: Session,
    raw_data: schemas.PostDutySchedules,
):
    staff_id: Union[int, float] = raw_data.staff_id
    facility_id: Union[int, float] = raw_data.facility_id
    schedule_date: str = convert_to_datetime(raw_data.schedule_date)
    shift: str = raw_data.shift
    department: str = raw_data.department
    notes: str = raw_data.notes
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "shift": shift,
        "staff_id": staff_id,
        "department": department,
        "facility_id": facility_id,
        "created_at_dt": created_at_dt,
        "schedule_date": schedule_date,
        "created_by_user_id": created_by_user_id,
    }
    new_duty_schedules = models.DutySchedules(**record_to_be_added)
    db.add(new_duty_schedules)
    db.commit()
    db.refresh(new_duty_schedules)
    duty_schedules_inserted_record = new_duty_schedules.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"duty_schedules_inserted_record": duty_schedules_inserted_record},
    }
    return res


async def get_immunization_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ImmunizationRecords)
    query = query.filter(and_(models.ImmunizationRecords.id == id))

    immunization_records_one = query.first()

    immunization_records_one = (
        (
            immunization_records_one.to_dict()
            if hasattr(immunization_records_one, "to_dict")
            else vars(immunization_records_one)
        )
        if immunization_records_one
        else immunization_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"immunization_records_one": immunization_records_one},
    }
    return res


async def post_immunization_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostImmunizationRecords,
):
    patient_id: Union[int, float] = raw_data.patient_id
    facility_id: Union[int, float] = raw_data.facility_id
    administered_by_staff_id: Union[int, float] = raw_data.administered_by_staff_id
    vaccine_name: str = raw_data.vaccine_name
    vaccine_code: str = raw_data.vaccine_code
    dose_number: Union[int, float] = raw_data.dose_number
    administered_date: str = convert_to_datetime(raw_data.administered_date)
    next_due_date: str = convert_to_datetime(raw_data.next_due_date)
    batch_number: str = raw_data.batch_number
    site: str = raw_data.site
    adverse_reaction_notes: str = raw_data.adverse_reaction_notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "site": site,
        "patient_id": patient_id,
        "dose_number": dose_number,
        "facility_id": facility_id,
        "batch_number": batch_number,
        "vaccine_code": vaccine_code,
        "vaccine_name": vaccine_name,
        "created_at_dt": created_at_dt,
        "next_due_date": next_due_date,
        "administered_date": administered_date,
        "adverse_reaction_notes": adverse_reaction_notes,
        "administered_by_staff_id": administered_by_staff_id,
    }
    new_immunization_records = models.ImmunizationRecords(**record_to_be_added)
    db.add(new_immunization_records)
    db.commit()
    db.refresh(new_immunization_records)
    immunization_records_inserted_record = new_immunization_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "immunization_records_inserted_record": immunization_records_inserted_record
        },
    }
    return res


async def put_immunization_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutImmunizationRecordsId,
):
    id: str = raw_data.id
    patient_id: Union[int, float] = raw_data.patient_id
    facility_id: Union[int, float] = raw_data.facility_id
    administered_by_staff_id: Union[int, float] = raw_data.administered_by_staff_id
    vaccine_name: str = raw_data.vaccine_name
    vaccine_code: str = raw_data.vaccine_code
    dose_number: Union[int, float] = raw_data.dose_number
    administered_date: str = convert_to_datetime(raw_data.administered_date)
    next_due_date: str = convert_to_datetime(raw_data.next_due_date)
    batch_number: str = raw_data.batch_number
    site: str = raw_data.site
    adverse_reaction_notes: str = raw_data.adverse_reaction_notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ImmunizationRecords)
    query = query.filter(and_(models.ImmunizationRecords.id == id))
    immunization_records_edited_record = query.first()

    if immunization_records_edited_record:
        for key, value in {
            "id": id,
            "site": site,
            "patient_id": patient_id,
            "dose_number": dose_number,
            "facility_id": facility_id,
            "batch_number": batch_number,
            "vaccine_code": vaccine_code,
            "vaccine_name": vaccine_name,
            "created_at_dt": created_at_dt,
            "next_due_date": next_due_date,
            "administered_date": administered_date,
            "adverse_reaction_notes": adverse_reaction_notes,
            "administered_by_staff_id": administered_by_staff_id,
        }.items():
            setattr(immunization_records_edited_record, key, value)

        db.commit()

        db.refresh(immunization_records_edited_record)

        immunization_records_edited_record = (
            immunization_records_edited_record.to_dict()
            if hasattr(immunization_records_edited_record, "to_dict")
            else vars(immunization_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "immunization_records_edited_record": immunization_records_edited_record
        },
    }
    return res


async def delete_immunization_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ImmunizationRecords)
    query = query.filter(and_(models.ImmunizationRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        immunization_records_deleted = record_to_delete.to_dict()
    else:
        immunization_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"immunization_records_deleted": immunization_records_deleted},
    }
    return res


async def post_equipment_inventory(
    request: Request,
    db: Session,
    raw_data: schemas.PostEquipmentInventory,
):
    facility_id: Union[int, float] = raw_data.facility_id
    equipment_name: str = raw_data.equipment_name
    equipment_code: str = raw_data.equipment_code
    category: str = raw_data.category
    serial_number: str = raw_data.serial_number
    purchase_date: str = convert_to_datetime(raw_data.purchase_date)
    warranty_expiry_date: str = convert_to_datetime(raw_data.warranty_expiry_date)
    status: str = raw_data.status
    last_maintenance_date: str = convert_to_datetime(raw_data.last_maintenance_date)
    next_maintenance_date: str = convert_to_datetime(raw_data.next_maintenance_date)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "category": category,
        "facility_id": facility_id,
        "created_at_dt": created_at_dt,
        "purchase_date": purchase_date,
        "serial_number": serial_number,
        "updated_at_dt": updated_at_dt,
        "equipment_code": equipment_code,
        "equipment_name": equipment_name,
        "warranty_expiry_date": warranty_expiry_date,
        "last_maintenance_date": last_maintenance_date,
        "next_maintenance_date": next_maintenance_date,
    }
    new_equipment_inventory = models.EquipmentInventory(**record_to_be_added)
    db.add(new_equipment_inventory)
    db.commit()
    db.refresh(new_equipment_inventory)
    equipment_inventory_inserted_record = new_equipment_inventory.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "equipment_inventory_inserted_record": equipment_inventory_inserted_record
        },
    }
    return res


async def put_equipment_inventory_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEquipmentInventoryId,
):
    id: str = raw_data.id
    facility_id: Union[int, float] = raw_data.facility_id
    equipment_name: str = raw_data.equipment_name
    equipment_code: str = raw_data.equipment_code
    category: str = raw_data.category
    serial_number: str = raw_data.serial_number
    purchase_date: str = convert_to_datetime(raw_data.purchase_date)
    warranty_expiry_date: str = convert_to_datetime(raw_data.warranty_expiry_date)
    status: str = raw_data.status
    last_maintenance_date: str = convert_to_datetime(raw_data.last_maintenance_date)
    next_maintenance_date: str = convert_to_datetime(raw_data.next_maintenance_date)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.EquipmentInventory)
    query = query.filter(and_(models.EquipmentInventory.id == id))
    equipment_inventory_edited_record = query.first()

    if equipment_inventory_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "category": category,
            "facility_id": facility_id,
            "created_at_dt": created_at_dt,
            "purchase_date": purchase_date,
            "serial_number": serial_number,
            "updated_at_dt": updated_at_dt,
            "equipment_code": equipment_code,
            "equipment_name": equipment_name,
            "warranty_expiry_date": warranty_expiry_date,
            "last_maintenance_date": last_maintenance_date,
            "next_maintenance_date": next_maintenance_date,
        }.items():
            setattr(equipment_inventory_edited_record, key, value)

        db.commit()

        db.refresh(equipment_inventory_edited_record)

        equipment_inventory_edited_record = (
            equipment_inventory_edited_record.to_dict()
            if hasattr(equipment_inventory_edited_record, "to_dict")
            else vars(equipment_inventory_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "equipment_inventory_edited_record": equipment_inventory_edited_record
        },
    }
    return res


async def delete_equipment_inventory_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EquipmentInventory)
    query = query.filter(and_(models.EquipmentInventory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        equipment_inventory_deleted = record_to_delete.to_dict()
    else:
        equipment_inventory_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"equipment_inventory_deleted": equipment_inventory_deleted},
    }
    return res


async def get_health_schemes(
    request: Request,
    db: Session,
):

    query = db.query(models.HealthSchemes)

    health_schemes_all = query.all()
    health_schemes_all = (
        [new_data.to_dict() for new_data in health_schemes_all]
        if health_schemes_all
        else health_schemes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_schemes_all": health_schemes_all},
    }
    return res


async def get_drug_indent_items(
    request: Request,
    db: Session,
):

    query = db.query(models.DrugIndentItems)

    drug_indent_items_all = query.all()
    drug_indent_items_all = (
        [new_data.to_dict() for new_data in drug_indent_items_all]
        if drug_indent_items_all
        else drug_indent_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drug_indent_items_all": drug_indent_items_all},
    }
    return res


async def get_health_schemes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HealthSchemes)
    query = query.filter(and_(models.HealthSchemes.id == id))

    health_schemes_one = query.first()

    health_schemes_one = (
        (
            health_schemes_one.to_dict()
            if hasattr(health_schemes_one, "to_dict")
            else vars(health_schemes_one)
        )
        if health_schemes_one
        else health_schemes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_schemes_one": health_schemes_one},
    }
    return res


async def post_health_schemes(
    request: Request,
    db: Session,
    raw_data: schemas.PostHealthSchemes,
):
    scheme_code: str = raw_data.scheme_code
    scheme_name: str = raw_data.scheme_name
    scheme_type: str = raw_data.scheme_type
    description: str = raw_data.description
    benefit_limit_amount: float = raw_data.benefit_limit_amount
    validity_months: Union[int, float] = raw_data.validity_months
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "description": description,
        "scheme_code": scheme_code,
        "scheme_name": scheme_name,
        "scheme_type": scheme_type,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "validity_months": validity_months,
        "benefit_limit_amount": benefit_limit_amount,
    }
    new_health_schemes = models.HealthSchemes(**record_to_be_added)
    db.add(new_health_schemes)
    db.commit()
    db.refresh(new_health_schemes)
    health_schemes_inserted_record = new_health_schemes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_schemes_inserted_record": health_schemes_inserted_record},
    }
    return res


async def get_beds(
    request: Request,
    db: Session,
):

    query = db.query(models.Beds)

    beds_all = query.all()
    beds_all = [new_data.to_dict() for new_data in beds_all] if beds_all else beds_all

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"beds_all": beds_all},
    }
    return res


async def get_staff_attendance(
    request: Request,
    db: Session,
):

    query = db.query(models.StaffAttendance)

    staff_attendance_all = query.all()
    staff_attendance_all = (
        [new_data.to_dict() for new_data in staff_attendance_all]
        if staff_attendance_all
        else staff_attendance_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_attendance_all": staff_attendance_all},
    }
    return res


async def get_staff_attendance_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StaffAttendance)
    query = query.filter(and_(models.StaffAttendance.id == id))

    staff_attendance_one = query.first()

    staff_attendance_one = (
        (
            staff_attendance_one.to_dict()
            if hasattr(staff_attendance_one, "to_dict")
            else vars(staff_attendance_one)
        )
        if staff_attendance_one
        else staff_attendance_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_attendance_one": staff_attendance_one},
    }
    return res


async def get_drug_indent_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DrugIndentItems)
    query = query.filter(and_(models.DrugIndentItems.id == id))

    drug_indent_items_one = query.first()

    drug_indent_items_one = (
        (
            drug_indent_items_one.to_dict()
            if hasattr(drug_indent_items_one, "to_dict")
            else vars(drug_indent_items_one)
        )
        if drug_indent_items_one
        else drug_indent_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drug_indent_items_one": drug_indent_items_one},
    }
    return res


async def post_drug_indent_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostDrugIndentItems,
):
    indent_request_id: Union[int, float] = raw_data.indent_request_id
    drug_inventory_id: Union[int, float] = raw_data.drug_inventory_id
    drug_name: str = raw_data.drug_name
    drug_code: str = raw_data.drug_code
    requested_quantity: Union[int, float] = raw_data.requested_quantity
    approved_quantity: Union[int, float] = raw_data.approved_quantity
    dispatched_quantity: Union[int, float] = raw_data.dispatched_quantity
    received_quantity: Union[int, float] = raw_data.received_quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "drug_code": drug_code,
        "drug_name": drug_name,
        "created_at_dt": created_at_dt,
        "approved_quantity": approved_quantity,
        "drug_inventory_id": drug_inventory_id,
        "indent_request_id": indent_request_id,
        "received_quantity": received_quantity,
        "requested_quantity": requested_quantity,
        "dispatched_quantity": dispatched_quantity,
    }
    new_drug_indent_items = models.DrugIndentItems(**record_to_be_added)
    db.add(new_drug_indent_items)
    db.commit()
    db.refresh(new_drug_indent_items)
    drug_indent_items_inserted_record = new_drug_indent_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "drug_indent_items_inserted_record": drug_indent_items_inserted_record
        },
    }
    return res


async def put_drug_indent_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDrugIndentItemsId,
):
    id: str = raw_data.id
    indent_request_id: Union[int, float] = raw_data.indent_request_id
    drug_inventory_id: Union[int, float] = raw_data.drug_inventory_id
    drug_name: str = raw_data.drug_name
    drug_code: str = raw_data.drug_code
    requested_quantity: Union[int, float] = raw_data.requested_quantity
    approved_quantity: Union[int, float] = raw_data.approved_quantity
    dispatched_quantity: Union[int, float] = raw_data.dispatched_quantity
    received_quantity: Union[int, float] = raw_data.received_quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DrugIndentItems)
    query = query.filter(and_(models.DrugIndentItems.id == id))
    drug_indent_items_edited_record = query.first()

    if drug_indent_items_edited_record:
        for key, value in {
            "id": id,
            "drug_code": drug_code,
            "drug_name": drug_name,
            "created_at_dt": created_at_dt,
            "approved_quantity": approved_quantity,
            "drug_inventory_id": drug_inventory_id,
            "indent_request_id": indent_request_id,
            "received_quantity": received_quantity,
            "requested_quantity": requested_quantity,
            "dispatched_quantity": dispatched_quantity,
        }.items():
            setattr(drug_indent_items_edited_record, key, value)

        db.commit()

        db.refresh(drug_indent_items_edited_record)

        drug_indent_items_edited_record = (
            drug_indent_items_edited_record.to_dict()
            if hasattr(drug_indent_items_edited_record, "to_dict")
            else vars(drug_indent_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drug_indent_items_edited_record": drug_indent_items_edited_record},
    }
    return res


async def delete_drug_indent_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DrugIndentItems)
    query = query.filter(and_(models.DrugIndentItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        drug_indent_items_deleted = record_to_delete.to_dict()
    else:
        drug_indent_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drug_indent_items_deleted": drug_indent_items_deleted},
    }
    return res


async def put_health_schemes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHealthSchemesId,
):
    id: str = raw_data.id
    scheme_code: str = raw_data.scheme_code
    scheme_name: str = raw_data.scheme_name
    scheme_type: str = raw_data.scheme_type
    description: str = raw_data.description
    benefit_limit_amount: float = raw_data.benefit_limit_amount
    validity_months: Union[int, float] = raw_data.validity_months
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.HealthSchemes)
    query = query.filter(and_(models.HealthSchemes.id == id))
    health_schemes_edited_record = query.first()

    if health_schemes_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "description": description,
            "scheme_code": scheme_code,
            "scheme_name": scheme_name,
            "scheme_type": scheme_type,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "validity_months": validity_months,
            "benefit_limit_amount": benefit_limit_amount,
        }.items():
            setattr(health_schemes_edited_record, key, value)

        db.commit()

        db.refresh(health_schemes_edited_record)

        health_schemes_edited_record = (
            health_schemes_edited_record.to_dict()
            if hasattr(health_schemes_edited_record, "to_dict")
            else vars(health_schemes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_schemes_edited_record": health_schemes_edited_record},
    }
    return res


async def get_prescription_items(
    request: Request,
    db: Session,
):

    query = db.query(models.PrescriptionItems)

    prescription_items_all = query.all()
    prescription_items_all = (
        [new_data.to_dict() for new_data in prescription_items_all]
        if prescription_items_all
        else prescription_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prescription_items_all": prescription_items_all},
    }
    return res


async def delete_health_schemes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HealthSchemes)
    query = query.filter(and_(models.HealthSchemes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        health_schemes_deleted = record_to_delete.to_dict()
    else:
        health_schemes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_schemes_deleted": health_schemes_deleted},
    }
    return res


async def get_prescription_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrescriptionItems)
    query = query.filter(and_(models.PrescriptionItems.id == id))

    prescription_items_one = query.first()

    prescription_items_one = (
        (
            prescription_items_one.to_dict()
            if hasattr(prescription_items_one, "to_dict")
            else vars(prescription_items_one)
        )
        if prescription_items_one
        else prescription_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prescription_items_one": prescription_items_one},
    }
    return res


async def get_opd_tokens(
    request: Request,
    db: Session,
):

    query = db.query(models.OpdTokens)

    opd_tokens_all = query.all()
    opd_tokens_all = (
        [new_data.to_dict() for new_data in opd_tokens_all]
        if opd_tokens_all
        else opd_tokens_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"opd_tokens_all": opd_tokens_all},
    }
    return res


async def get_beds_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Beds)
    query = query.filter(and_(models.Beds.id == id))

    beds_one = query.first()

    beds_one = (
        (beds_one.to_dict() if hasattr(beds_one, "to_dict") else vars(beds_one))
        if beds_one
        else beds_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"beds_one": beds_one},
    }
    return res


async def get_ambulances(
    request: Request,
    db: Session,
):

    query = db.query(models.Ambulances)

    ambulances_all = query.all()
    ambulances_all = (
        [new_data.to_dict() for new_data in ambulances_all]
        if ambulances_all
        else ambulances_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ambulances_all": ambulances_all},
    }
    return res


async def post_beds(
    request: Request,
    db: Session,
    raw_data: schemas.PostBeds,
):
    ward_id: Union[int, float] = raw_data.ward_id
    facility_id: Union[int, float] = raw_data.facility_id
    bed_number: str = raw_data.bed_number
    status: str = raw_data.status
    current_patient_id: Union[int, float] = raw_data.current_patient_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "ward_id": ward_id,
        "bed_number": bed_number,
        "facility_id": facility_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "current_patient_id": current_patient_id,
    }
    new_beds = models.Beds(**record_to_be_added)
    db.add(new_beds)
    db.commit()
    db.refresh(new_beds)
    beds_inserted_record = new_beds.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"beds_inserted_record": beds_inserted_record},
    }
    return res


async def get_ambulances_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Ambulances)
    query = query.filter(and_(models.Ambulances.id == id))

    ambulances_one = query.first()

    ambulances_one = (
        (
            ambulances_one.to_dict()
            if hasattr(ambulances_one, "to_dict")
            else vars(ambulances_one)
        )
        if ambulances_one
        else ambulances_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ambulances_one": ambulances_one},
    }
    return res


async def post_ambulances(
    request: Request,
    db: Session,
    raw_data: schemas.PostAmbulances,
):
    facility_id: Union[int, float] = raw_data.facility_id
    vehicle_number: str = raw_data.vehicle_number
    vehicle_type: str = raw_data.vehicle_type
    driver_staff_id: Union[int, float] = raw_data.driver_staff_id
    status: str = raw_data.status
    gps_lat: float = raw_data.gps_lat
    gps_lng: float = raw_data.gps_lng
    last_location_updated_dt: str = convert_to_datetime(
        raw_data.last_location_updated_dt
    )
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "gps_lat": gps_lat,
        "gps_lng": gps_lng,
        "facility_id": facility_id,
        "vehicle_type": vehicle_type,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "vehicle_number": vehicle_number,
        "driver_staff_id": driver_staff_id,
        "last_location_updated_dt": last_location_updated_dt,
    }
    new_ambulances = models.Ambulances(**record_to_be_added)
    db.add(new_ambulances)
    db.commit()
    db.refresh(new_ambulances)
    ambulances_inserted_record = new_ambulances.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ambulances_inserted_record": ambulances_inserted_record},
    }
    return res


async def post_staff_attendance(
    request: Request,
    db: Session,
    raw_data: schemas.PostStaffAttendance,
):
    staff_id: Union[int, float] = raw_data.staff_id
    facility_id: Union[int, float] = raw_data.facility_id
    attendance_date: str = convert_to_datetime(raw_data.attendance_date)
    check_in_dt: str = convert_to_datetime(raw_data.check_in_dt)
    check_out_dt: str = convert_to_datetime(raw_data.check_out_dt)
    status: str = raw_data.status
    remarks: str = raw_data.remarks
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "remarks": remarks,
        "staff_id": staff_id,
        "check_in_dt": check_in_dt,
        "facility_id": facility_id,
        "check_out_dt": check_out_dt,
        "created_at_dt": created_at_dt,
        "attendance_date": attendance_date,
    }
    new_staff_attendance = models.StaffAttendance(**record_to_be_added)
    db.add(new_staff_attendance)
    db.commit()
    db.refresh(new_staff_attendance)
    staff_attendance_inserted_record = new_staff_attendance.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_attendance_inserted_record": staff_attendance_inserted_record},
    }
    return res


async def put_staff_attendance_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStaffAttendanceId,
):
    id: str = raw_data.id
    staff_id: Union[int, float] = raw_data.staff_id
    facility_id: Union[int, float] = raw_data.facility_id
    attendance_date: str = convert_to_datetime(raw_data.attendance_date)
    check_in_dt: str = convert_to_datetime(raw_data.check_in_dt)
    check_out_dt: str = convert_to_datetime(raw_data.check_out_dt)
    status: str = raw_data.status
    remarks: str = raw_data.remarks
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StaffAttendance)
    query = query.filter(and_(models.StaffAttendance.id == id))
    staff_attendance_edited_record = query.first()

    if staff_attendance_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "remarks": remarks,
            "staff_id": staff_id,
            "check_in_dt": check_in_dt,
            "facility_id": facility_id,
            "check_out_dt": check_out_dt,
            "created_at_dt": created_at_dt,
            "attendance_date": attendance_date,
        }.items():
            setattr(staff_attendance_edited_record, key, value)

        db.commit()

        db.refresh(staff_attendance_edited_record)

        staff_attendance_edited_record = (
            staff_attendance_edited_record.to_dict()
            if hasattr(staff_attendance_edited_record, "to_dict")
            else vars(staff_attendance_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_attendance_edited_record": staff_attendance_edited_record},
    }
    return res


async def get_ipd_admissions(
    request: Request,
    db: Session,
):

    query = db.query(models.IpdAdmissions)

    ipd_admissions_all = query.all()
    ipd_admissions_all = (
        [new_data.to_dict() for new_data in ipd_admissions_all]
        if ipd_admissions_all
        else ipd_admissions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ipd_admissions_all": ipd_admissions_all},
    }
    return res


async def get_ipd_admissions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IpdAdmissions)
    query = query.filter(and_(models.IpdAdmissions.id == id))

    ipd_admissions_one = query.first()

    ipd_admissions_one = (
        (
            ipd_admissions_one.to_dict()
            if hasattr(ipd_admissions_one, "to_dict")
            else vars(ipd_admissions_one)
        )
        if ipd_admissions_one
        else ipd_admissions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ipd_admissions_one": ipd_admissions_one},
    }
    return res


async def get_scheme_claims(
    request: Request,
    db: Session,
):

    query = db.query(models.SchemeClaims)

    scheme_claims_all = query.all()
    scheme_claims_all = (
        [new_data.to_dict() for new_data in scheme_claims_all]
        if scheme_claims_all
        else scheme_claims_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scheme_claims_all": scheme_claims_all},
    }
    return res


async def post_prescription_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrescriptionItems,
):
    prescription_id: Union[int, float] = raw_data.prescription_id
    drug_inventory_id: Union[int, float] = raw_data.drug_inventory_id
    drug_name: str = raw_data.drug_name
    drug_code: str = raw_data.drug_code
    dosage: str = raw_data.dosage
    frequency: str = raw_data.frequency
    duration_days: Union[int, float] = raw_data.duration_days
    quantity_prescribed: Union[int, float] = raw_data.quantity_prescribed
    quantity_dispensed: Union[int, float] = raw_data.quantity_dispensed
    is_scheme_covered: Union[int, float] = raw_data.is_scheme_covered
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "dosage": dosage,
        "drug_code": drug_code,
        "drug_name": drug_name,
        "frequency": frequency,
        "created_at_dt": created_at_dt,
        "duration_days": duration_days,
        "prescription_id": prescription_id,
        "drug_inventory_id": drug_inventory_id,
        "is_scheme_covered": is_scheme_covered,
        "quantity_dispensed": quantity_dispensed,
        "quantity_prescribed": quantity_prescribed,
    }
    new_prescription_items = models.PrescriptionItems(**record_to_be_added)
    db.add(new_prescription_items)
    db.commit()
    db.refresh(new_prescription_items)
    prescription_items_inserted_record = new_prescription_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "prescription_items_inserted_record": prescription_items_inserted_record
        },
    }
    return res


async def put_prescription_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPrescriptionItemsId,
):
    id: str = raw_data.id
    prescription_id: Union[int, float] = raw_data.prescription_id
    drug_inventory_id: Union[int, float] = raw_data.drug_inventory_id
    drug_name: str = raw_data.drug_name
    drug_code: str = raw_data.drug_code
    dosage: str = raw_data.dosage
    frequency: str = raw_data.frequency
    duration_days: Union[int, float] = raw_data.duration_days
    quantity_prescribed: Union[int, float] = raw_data.quantity_prescribed
    quantity_dispensed: Union[int, float] = raw_data.quantity_dispensed
    is_scheme_covered: Union[int, float] = raw_data.is_scheme_covered
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PrescriptionItems)
    query = query.filter(and_(models.PrescriptionItems.id == id))
    prescription_items_edited_record = query.first()

    if prescription_items_edited_record:
        for key, value in {
            "id": id,
            "dosage": dosage,
            "drug_code": drug_code,
            "drug_name": drug_name,
            "frequency": frequency,
            "created_at_dt": created_at_dt,
            "duration_days": duration_days,
            "prescription_id": prescription_id,
            "drug_inventory_id": drug_inventory_id,
            "is_scheme_covered": is_scheme_covered,
            "quantity_dispensed": quantity_dispensed,
            "quantity_prescribed": quantity_prescribed,
        }.items():
            setattr(prescription_items_edited_record, key, value)

        db.commit()

        db.refresh(prescription_items_edited_record)

        prescription_items_edited_record = (
            prescription_items_edited_record.to_dict()
            if hasattr(prescription_items_edited_record, "to_dict")
            else vars(prescription_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prescription_items_edited_record": prescription_items_edited_record},
    }
    return res


async def delete_prescription_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrescriptionItems)
    query = query.filter(and_(models.PrescriptionItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        prescription_items_deleted = record_to_delete.to_dict()
    else:
        prescription_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prescription_items_deleted": prescription_items_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def delete_staff_attendance_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StaffAttendance)
    query = query.filter(and_(models.StaffAttendance.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        staff_attendance_deleted = record_to_delete.to_dict()
    else:
        staff_attendance_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_attendance_deleted": staff_attendance_deleted},
    }
    return res


async def get_scheduled_reports(
    request: Request,
    db: Session,
):

    query = db.query(models.ScheduledReports)

    scheduled_reports_all = query.all()
    scheduled_reports_all = (
        [new_data.to_dict() for new_data in scheduled_reports_all]
        if scheduled_reports_all
        else scheduled_reports_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scheduled_reports_all": scheduled_reports_all},
    }
    return res


async def get_scheduled_reports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ScheduledReports)
    query = query.filter(and_(models.ScheduledReports.id == id))

    scheduled_reports_one = query.first()

    scheduled_reports_one = (
        (
            scheduled_reports_one.to_dict()
            if hasattr(scheduled_reports_one, "to_dict")
            else vars(scheduled_reports_one)
        )
        if scheduled_reports_one
        else scheduled_reports_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scheduled_reports_one": scheduled_reports_one},
    }
    return res


async def post_scheduled_reports(
    request: Request,
    db: Session,
    raw_data: schemas.PostScheduledReports,
):
    template_id: Union[int, float] = raw_data.template_id
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    frequency: str = raw_data.frequency
    next_run_dt: str = convert_to_datetime(raw_data.next_run_dt)
    last_run_dt: str = convert_to_datetime(raw_data.last_run_dt)
    delivery_emails: str = raw_data.delivery_emails
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "frequency": frequency,
        "is_active": is_active,
        "last_run_dt": last_run_dt,
        "next_run_dt": next_run_dt,
        "template_id": template_id,
        "created_at_dt": created_at_dt,
        "delivery_emails": delivery_emails,
        "created_by_user_id": created_by_user_id,
    }
    new_scheduled_reports = models.ScheduledReports(**record_to_be_added)
    db.add(new_scheduled_reports)
    db.commit()
    db.refresh(new_scheduled_reports)
    scheduled_reports_inserted_record = new_scheduled_reports.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "scheduled_reports_inserted_record": scheduled_reports_inserted_record
        },
    }
    return res


async def post_user_facility_access(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserFacilityAccess,
):
    user_id: Union[int, float] = raw_data.user_id
    facility_id: Union[int, float] = raw_data.facility_id
    access_level: str = raw_data.access_level
    granted_by_user_id: Union[int, float] = raw_data.granted_by_user_id
    granted_dt: str = convert_to_datetime(raw_data.granted_dt)
    revoked_dt: str = convert_to_datetime(raw_data.revoked_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_active": is_active,
        "granted_dt": granted_dt,
        "revoked_dt": revoked_dt,
        "facility_id": facility_id,
        "access_level": access_level,
        "created_at_dt": created_at_dt,
        "granted_by_user_id": granted_by_user_id,
    }
    new_user_facility_access = models.UserFacilityAccess(**record_to_be_added)
    db.add(new_user_facility_access)
    db.commit()
    db.refresh(new_user_facility_access)
    user_facility_access_inserted_record = new_user_facility_access.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_facility_access_inserted_record": user_facility_access_inserted_record
        },
    }
    return res


async def put_beds_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBedsId,
):
    id: str = raw_data.id
    ward_id: Union[int, float] = raw_data.ward_id
    facility_id: Union[int, float] = raw_data.facility_id
    bed_number: str = raw_data.bed_number
    status: str = raw_data.status
    current_patient_id: Union[int, float] = raw_data.current_patient_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Beds)
    query = query.filter(and_(models.Beds.id == id))
    beds_edited_record = query.first()

    if beds_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "ward_id": ward_id,
            "bed_number": bed_number,
            "facility_id": facility_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "current_patient_id": current_patient_id,
        }.items():
            setattr(beds_edited_record, key, value)

        db.commit()

        db.refresh(beds_edited_record)

        beds_edited_record = (
            beds_edited_record.to_dict()
            if hasattr(beds_edited_record, "to_dict")
            else vars(beds_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"beds_edited_record": beds_edited_record},
    }
    return res


async def delete_beds_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Beds)
    query = query.filter(and_(models.Beds.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        beds_deleted = record_to_delete.to_dict()
    else:
        beds_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"beds_deleted": beds_deleted},
    }
    return res


async def get_scheme_claims_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SchemeClaims)
    query = query.filter(and_(models.SchemeClaims.id == id))

    scheme_claims_one = query.first()

    scheme_claims_one = (
        (
            scheme_claims_one.to_dict()
            if hasattr(scheme_claims_one, "to_dict")
            else vars(scheme_claims_one)
        )
        if scheme_claims_one
        else scheme_claims_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scheme_claims_one": scheme_claims_one},
    }
    return res


async def post_scheme_claims(
    request: Request,
    db: Session,
    raw_data: schemas.PostSchemeClaims,
):
    enrollment_id: Union[int, float] = raw_data.enrollment_id
    patient_id: Union[int, float] = raw_data.patient_id
    visit_id: Union[int, float] = raw_data.visit_id
    facility_id: Union[int, float] = raw_data.facility_id
    claim_reference_number: str = raw_data.claim_reference_number
    claim_amount: float = raw_data.claim_amount
    approved_amount: float = raw_data.approved_amount
    status: str = raw_data.status
    pre_auth_code: str = raw_data.pre_auth_code
    pre_auth_dt: str = convert_to_datetime(raw_data.pre_auth_dt)
    submitted_dt: str = convert_to_datetime(raw_data.submitted_dt)
    approved_dt: str = convert_to_datetime(raw_data.approved_dt)
    rejection_reason: str = raw_data.rejection_reason
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "visit_id": visit_id,
        "patient_id": patient_id,
        "approved_dt": approved_dt,
        "facility_id": facility_id,
        "pre_auth_dt": pre_auth_dt,
        "claim_amount": claim_amount,
        "submitted_dt": submitted_dt,
        "created_at_dt": created_at_dt,
        "enrollment_id": enrollment_id,
        "pre_auth_code": pre_auth_code,
        "updated_at_dt": updated_at_dt,
        "approved_amount": approved_amount,
        "rejection_reason": rejection_reason,
        "claim_reference_number": claim_reference_number,
    }
    new_scheme_claims = models.SchemeClaims(**record_to_be_added)
    db.add(new_scheme_claims)
    db.commit()
    db.refresh(new_scheme_claims)
    scheme_claims_inserted_record = new_scheme_claims.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scheme_claims_inserted_record": scheme_claims_inserted_record},
    }
    return res


async def put_scheme_claims_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSchemeClaimsId,
):
    id: str = raw_data.id
    enrollment_id: Union[int, float] = raw_data.enrollment_id
    patient_id: Union[int, float] = raw_data.patient_id
    visit_id: Union[int, float] = raw_data.visit_id
    facility_id: Union[int, float] = raw_data.facility_id
    claim_reference_number: str = raw_data.claim_reference_number
    claim_amount: float = raw_data.claim_amount
    approved_amount: float = raw_data.approved_amount
    status: str = raw_data.status
    pre_auth_code: str = raw_data.pre_auth_code
    pre_auth_dt: str = convert_to_datetime(raw_data.pre_auth_dt)
    submitted_dt: str = convert_to_datetime(raw_data.submitted_dt)
    approved_dt: str = convert_to_datetime(raw_data.approved_dt)
    rejection_reason: str = raw_data.rejection_reason
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SchemeClaims)
    query = query.filter(and_(models.SchemeClaims.id == id))
    scheme_claims_edited_record = query.first()

    if scheme_claims_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "visit_id": visit_id,
            "patient_id": patient_id,
            "approved_dt": approved_dt,
            "facility_id": facility_id,
            "pre_auth_dt": pre_auth_dt,
            "claim_amount": claim_amount,
            "submitted_dt": submitted_dt,
            "created_at_dt": created_at_dt,
            "enrollment_id": enrollment_id,
            "pre_auth_code": pre_auth_code,
            "updated_at_dt": updated_at_dt,
            "approved_amount": approved_amount,
            "rejection_reason": rejection_reason,
            "claim_reference_number": claim_reference_number,
        }.items():
            setattr(scheme_claims_edited_record, key, value)

        db.commit()

        db.refresh(scheme_claims_edited_record)

        scheme_claims_edited_record = (
            scheme_claims_edited_record.to_dict()
            if hasattr(scheme_claims_edited_record, "to_dict")
            else vars(scheme_claims_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scheme_claims_edited_record": scheme_claims_edited_record},
    }
    return res


async def delete_scheme_claims_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SchemeClaims)
    query = query.filter(and_(models.SchemeClaims.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        scheme_claims_deleted = record_to_delete.to_dict()
    else:
        scheme_claims_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scheme_claims_deleted": scheme_claims_deleted},
    }
    return res


async def post_ipd_admissions(
    request: Request,
    db: Session,
    raw_data: schemas.PostIpdAdmissions,
):
    visit_id: Union[int, float] = raw_data.visit_id
    patient_id: Union[int, float] = raw_data.patient_id
    facility_id: Union[int, float] = raw_data.facility_id
    ward_id: Union[int, float] = raw_data.ward_id
    bed_id: Union[int, float] = raw_data.bed_id
    attending_doctor_id: Union[int, float] = raw_data.attending_doctor_id
    admission_diagnosis: str = raw_data.admission_diagnosis
    scheme_authorization_code: str = raw_data.scheme_authorization_code
    admission_dt: str = convert_to_datetime(raw_data.admission_dt)
    expected_discharge_dt: str = convert_to_datetime(raw_data.expected_discharge_dt)
    actual_discharge_dt: str = convert_to_datetime(raw_data.actual_discharge_dt)
    discharge_summary: str = raw_data.discharge_summary
    total_bill_amount: float = raw_data.total_bill_amount
    scheme_deduction_amount: float = raw_data.scheme_deduction_amount
    net_payable_amount: float = raw_data.net_payable_amount
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bed_id": bed_id,
        "status": status,
        "ward_id": ward_id,
        "visit_id": visit_id,
        "patient_id": patient_id,
        "facility_id": facility_id,
        "admission_dt": admission_dt,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "discharge_summary": discharge_summary,
        "total_bill_amount": total_bill_amount,
        "net_payable_amount": net_payable_amount,
        "actual_discharge_dt": actual_discharge_dt,
        "admission_diagnosis": admission_diagnosis,
        "attending_doctor_id": attending_doctor_id,
        "expected_discharge_dt": expected_discharge_dt,
        "scheme_deduction_amount": scheme_deduction_amount,
        "scheme_authorization_code": scheme_authorization_code,
    }
    new_ipd_admissions = models.IpdAdmissions(**record_to_be_added)
    db.add(new_ipd_admissions)
    db.commit()
    db.refresh(new_ipd_admissions)
    ipd_admissions_inserted_record = new_ipd_admissions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ipd_admissions_inserted_record": ipd_admissions_inserted_record},
    }
    return res


async def put_ipd_admissions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutIpdAdmissionsId,
):
    id: str = raw_data.id
    visit_id: Union[int, float] = raw_data.visit_id
    patient_id: Union[int, float] = raw_data.patient_id
    facility_id: Union[int, float] = raw_data.facility_id
    ward_id: Union[int, float] = raw_data.ward_id
    bed_id: Union[int, float] = raw_data.bed_id
    attending_doctor_id: Union[int, float] = raw_data.attending_doctor_id
    admission_diagnosis: str = raw_data.admission_diagnosis
    scheme_authorization_code: str = raw_data.scheme_authorization_code
    admission_dt: str = convert_to_datetime(raw_data.admission_dt)
    expected_discharge_dt: str = convert_to_datetime(raw_data.expected_discharge_dt)
    actual_discharge_dt: str = convert_to_datetime(raw_data.actual_discharge_dt)
    discharge_summary: str = raw_data.discharge_summary
    total_bill_amount: float = raw_data.total_bill_amount
    scheme_deduction_amount: float = raw_data.scheme_deduction_amount
    net_payable_amount: float = raw_data.net_payable_amount
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.IpdAdmissions)
    query = query.filter(and_(models.IpdAdmissions.id == id))
    ipd_admissions_edited_record = query.first()

    if ipd_admissions_edited_record:
        for key, value in {
            "id": id,
            "bed_id": bed_id,
            "status": status,
            "ward_id": ward_id,
            "visit_id": visit_id,
            "patient_id": patient_id,
            "facility_id": facility_id,
            "admission_dt": admission_dt,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "discharge_summary": discharge_summary,
            "total_bill_amount": total_bill_amount,
            "net_payable_amount": net_payable_amount,
            "actual_discharge_dt": actual_discharge_dt,
            "admission_diagnosis": admission_diagnosis,
            "attending_doctor_id": attending_doctor_id,
            "expected_discharge_dt": expected_discharge_dt,
            "scheme_deduction_amount": scheme_deduction_amount,
            "scheme_authorization_code": scheme_authorization_code,
        }.items():
            setattr(ipd_admissions_edited_record, key, value)

        db.commit()

        db.refresh(ipd_admissions_edited_record)

        ipd_admissions_edited_record = (
            ipd_admissions_edited_record.to_dict()
            if hasattr(ipd_admissions_edited_record, "to_dict")
            else vars(ipd_admissions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ipd_admissions_edited_record": ipd_admissions_edited_record},
    }
    return res


async def delete_ipd_admissions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IpdAdmissions)
    query = query.filter(and_(models.IpdAdmissions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ipd_admissions_deleted = record_to_delete.to_dict()
    else:
        ipd_admissions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ipd_admissions_deleted": ipd_admissions_deleted},
    }
    return res


async def get_patients(
    request: Request,
    db: Session,
):

    query = db.query(models.Patients)

    patients_all = query.all()
    patients_all = (
        [new_data.to_dict() for new_data in patients_all]
        if patients_all
        else patients_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"patients_all": patients_all},
    }
    return res


async def get_patients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Patients)
    query = query.filter(and_(models.Patients.id == id))

    patients_one = query.first()

    patients_one = (
        (
            patients_one.to_dict()
            if hasattr(patients_one, "to_dict")
            else vars(patients_one)
        )
        if patients_one
        else patients_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"patients_one": patients_one},
    }
    return res


async def put_ambulances_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAmbulancesId,
):
    id: str = raw_data.id
    facility_id: Union[int, float] = raw_data.facility_id
    vehicle_number: str = raw_data.vehicle_number
    vehicle_type: str = raw_data.vehicle_type
    driver_staff_id: Union[int, float] = raw_data.driver_staff_id
    status: str = raw_data.status
    gps_lat: float = raw_data.gps_lat
    gps_lng: float = raw_data.gps_lng
    last_location_updated_dt: str = convert_to_datetime(
        raw_data.last_location_updated_dt
    )
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Ambulances)
    query = query.filter(and_(models.Ambulances.id == id))
    ambulances_edited_record = query.first()

    if ambulances_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "gps_lat": gps_lat,
            "gps_lng": gps_lng,
            "facility_id": facility_id,
            "vehicle_type": vehicle_type,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "vehicle_number": vehicle_number,
            "driver_staff_id": driver_staff_id,
            "last_location_updated_dt": last_location_updated_dt,
        }.items():
            setattr(ambulances_edited_record, key, value)

        db.commit()

        db.refresh(ambulances_edited_record)

        ambulances_edited_record = (
            ambulances_edited_record.to_dict()
            if hasattr(ambulances_edited_record, "to_dict")
            else vars(ambulances_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ambulances_edited_record": ambulances_edited_record},
    }
    return res


async def delete_ambulances_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Ambulances)
    query = query.filter(and_(models.Ambulances.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ambulances_deleted = record_to_delete.to_dict()
    else:
        ambulances_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ambulances_deleted": ambulances_deleted},
    }
    return res


async def get_drug_inventory(
    request: Request,
    db: Session,
):

    query = db.query(models.DrugInventory)

    drug_inventory_all = query.all()
    drug_inventory_all = (
        [new_data.to_dict() for new_data in drug_inventory_all]
        if drug_inventory_all
        else drug_inventory_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drug_inventory_all": drug_inventory_all},
    }
    return res


async def get_drug_inventory_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DrugInventory)
    query = query.filter(and_(models.DrugInventory.id == id))

    drug_inventory_one = query.first()

    drug_inventory_one = (
        (
            drug_inventory_one.to_dict()
            if hasattr(drug_inventory_one, "to_dict")
            else vars(drug_inventory_one)
        )
        if drug_inventory_one
        else drug_inventory_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drug_inventory_one": drug_inventory_one},
    }
    return res


async def get_staff_members(
    request: Request,
    db: Session,
):

    query = db.query(models.StaffMembers)

    staff_members_all = query.all()
    staff_members_all = (
        [new_data.to_dict() for new_data in staff_members_all]
        if staff_members_all
        else staff_members_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_members_all": staff_members_all},
    }
    return res


async def post_drug_inventory(
    request: Request,
    db: Session,
    raw_data: schemas.PostDrugInventory,
):
    facility_id: Union[int, float] = raw_data.facility_id
    drug_name: str = raw_data.drug_name
    drug_code: str = raw_data.drug_code
    batch_number: str = raw_data.batch_number
    quantity_available: Union[int, float] = raw_data.quantity_available
    minimum_threshold: Union[int, float] = raw_data.minimum_threshold
    unit_of_measure: str = raw_data.unit_of_measure
    scheme_category: str = raw_data.scheme_category
    expiry_date: str = convert_to_datetime(raw_data.expiry_date)
    last_restocked_dt: str = convert_to_datetime(raw_data.last_restocked_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "drug_code": drug_code,
        "drug_name": drug_name,
        "expiry_date": expiry_date,
        "facility_id": facility_id,
        "batch_number": batch_number,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "scheme_category": scheme_category,
        "unit_of_measure": unit_of_measure,
        "last_restocked_dt": last_restocked_dt,
        "minimum_threshold": minimum_threshold,
        "quantity_available": quantity_available,
    }
    new_drug_inventory = models.DrugInventory(**record_to_be_added)
    db.add(new_drug_inventory)
    db.commit()
    db.refresh(new_drug_inventory)
    drug_inventory_inserted_record = new_drug_inventory.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drug_inventory_inserted_record": drug_inventory_inserted_record},
    }
    return res


async def put_drug_inventory_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDrugInventoryId,
):
    id: str = raw_data.id
    facility_id: Union[int, float] = raw_data.facility_id
    drug_name: str = raw_data.drug_name
    drug_code: str = raw_data.drug_code
    batch_number: str = raw_data.batch_number
    quantity_available: Union[int, float] = raw_data.quantity_available
    minimum_threshold: Union[int, float] = raw_data.minimum_threshold
    unit_of_measure: str = raw_data.unit_of_measure
    scheme_category: str = raw_data.scheme_category
    expiry_date: str = convert_to_datetime(raw_data.expiry_date)
    last_restocked_dt: str = convert_to_datetime(raw_data.last_restocked_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.DrugInventory)
    query = query.filter(and_(models.DrugInventory.id == id))
    drug_inventory_edited_record = query.first()

    if drug_inventory_edited_record:
        for key, value in {
            "id": id,
            "drug_code": drug_code,
            "drug_name": drug_name,
            "expiry_date": expiry_date,
            "facility_id": facility_id,
            "batch_number": batch_number,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "scheme_category": scheme_category,
            "unit_of_measure": unit_of_measure,
            "last_restocked_dt": last_restocked_dt,
            "minimum_threshold": minimum_threshold,
            "quantity_available": quantity_available,
        }.items():
            setattr(drug_inventory_edited_record, key, value)

        db.commit()

        db.refresh(drug_inventory_edited_record)

        drug_inventory_edited_record = (
            drug_inventory_edited_record.to_dict()
            if hasattr(drug_inventory_edited_record, "to_dict")
            else vars(drug_inventory_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drug_inventory_edited_record": drug_inventory_edited_record},
    }
    return res


async def delete_drug_inventory_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DrugInventory)
    query = query.filter(and_(models.DrugInventory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        drug_inventory_deleted = record_to_delete.to_dict()
    else:
        drug_inventory_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drug_inventory_deleted": drug_inventory_deleted},
    }
    return res


async def get_audit_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.AuditLogs)

    audit_logs_all = query.all()
    audit_logs_all = (
        [new_data.to_dict() for new_data in audit_logs_all]
        if audit_logs_all
        else audit_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_all": audit_logs_all},
    }
    return res


async def get_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))

    audit_logs_one = query.first()

    audit_logs_one = (
        (
            audit_logs_one.to_dict()
            if hasattr(audit_logs_one, "to_dict")
            else vars(audit_logs_one)
        )
        if audit_logs_one
        else audit_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_one": audit_logs_one},
    }
    return res


async def post_audit_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostAuditLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    facility_id: Union[int, float] = raw_data.facility_id
    action: str = raw_data.action
    table_name: str = raw_data.table_name
    record_id: Union[int, float] = raw_data.record_id
    old_values: str = raw_data.old_values
    new_values: str = raw_data.new_values
    ip_address: str = raw_data.ip_address
    user_agent: str = raw_data.user_agent
    action_dt: str = convert_to_datetime(raw_data.action_dt)

    record_to_be_added = {
        "action": action,
        "user_id": user_id,
        "action_dt": action_dt,
        "record_id": record_id,
        "ip_address": ip_address,
        "new_values": new_values,
        "old_values": old_values,
        "table_name": table_name,
        "user_agent": user_agent,
        "facility_id": facility_id,
    }
    new_audit_logs = models.AuditLogs(**record_to_be_added)
    db.add(new_audit_logs)
    db.commit()
    db.refresh(new_audit_logs)
    audit_logs_inserted_record = new_audit_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_inserted_record": audit_logs_inserted_record},
    }
    return res


async def put_audit_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAuditLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    facility_id: Union[int, float] = raw_data.facility_id
    action: str = raw_data.action
    table_name: str = raw_data.table_name
    record_id: Union[int, float] = raw_data.record_id
    old_values: str = raw_data.old_values
    new_values: str = raw_data.new_values
    ip_address: str = raw_data.ip_address
    user_agent: str = raw_data.user_agent
    action_dt: str = convert_to_datetime(raw_data.action_dt)

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))
    audit_logs_edited_record = query.first()

    if audit_logs_edited_record:
        for key, value in {
            "id": id,
            "action": action,
            "user_id": user_id,
            "action_dt": action_dt,
            "record_id": record_id,
            "ip_address": ip_address,
            "new_values": new_values,
            "old_values": old_values,
            "table_name": table_name,
            "user_agent": user_agent,
            "facility_id": facility_id,
        }.items():
            setattr(audit_logs_edited_record, key, value)

        db.commit()

        db.refresh(audit_logs_edited_record)

        audit_logs_edited_record = (
            audit_logs_edited_record.to_dict()
            if hasattr(audit_logs_edited_record, "to_dict")
            else vars(audit_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_edited_record": audit_logs_edited_record},
    }
    return res


async def delete_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        audit_logs_deleted = record_to_delete.to_dict()
    else:
        audit_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_deleted": audit_logs_deleted},
    }
    return res


async def post_patients(
    request: Request,
    db: Session,
    raw_data: schemas.PostPatients,
):
    aadhaar_number: str = raw_data.aadhaar_number
    jan_aadhaar_id: str = raw_data.jan_aadhaar_id
    full_name: str = raw_data.full_name
    dob: str = raw_data.dob
    gender: str = raw_data.gender
    mobile: str = raw_data.mobile
    village: str = raw_data.village
    block: str = raw_data.block
    district: str = raw_data.district
    facility_id: Union[int, float] = raw_data.facility_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "dob": dob,
        "block": block,
        "gender": gender,
        "mobile": mobile,
        "village": village,
        "district": district,
        "full_name": full_name,
        "facility_id": facility_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "aadhaar_number": aadhaar_number,
        "jan_aadhaar_id": jan_aadhaar_id,
    }
    new_patients = models.Patients(**record_to_be_added)
    db.add(new_patients)
    db.commit()
    db.refresh(new_patients)
    patients_inserted_record = new_patients.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"patients_inserted_record": patients_inserted_record},
    }
    return res


async def put_patients_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPatientsId,
):
    id: str = raw_data.id
    aadhaar_number: str = raw_data.aadhaar_number
    jan_aadhaar_id: str = raw_data.jan_aadhaar_id
    full_name: str = raw_data.full_name
    dob: str = raw_data.dob
    gender: str = raw_data.gender
    mobile: str = raw_data.mobile
    village: str = raw_data.village
    block: str = raw_data.block
    district: str = raw_data.district
    facility_id: Union[int, float] = raw_data.facility_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Patients)
    query = query.filter(and_(models.Patients.id == id))
    patients_edited_record = query.first()

    if patients_edited_record:
        for key, value in {
            "id": id,
            "dob": dob,
            "block": block,
            "gender": gender,
            "mobile": mobile,
            "village": village,
            "district": district,
            "full_name": full_name,
            "facility_id": facility_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "aadhaar_number": aadhaar_number,
            "jan_aadhaar_id": jan_aadhaar_id,
        }.items():
            setattr(patients_edited_record, key, value)

        db.commit()

        db.refresh(patients_edited_record)

        patients_edited_record = (
            patients_edited_record.to_dict()
            if hasattr(patients_edited_record, "to_dict")
            else vars(patients_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"patients_edited_record": patients_edited_record},
    }
    return res


async def delete_patients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Patients)
    query = query.filter(and_(models.Patients.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        patients_deleted = record_to_delete.to_dict()
    else:
        patients_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"patients_deleted": patients_deleted},
    }
    return res


async def get_opd_tokens_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OpdTokens)
    query = query.filter(and_(models.OpdTokens.id == id))

    opd_tokens_one = query.first()

    opd_tokens_one = (
        (
            opd_tokens_one.to_dict()
            if hasattr(opd_tokens_one, "to_dict")
            else vars(opd_tokens_one)
        )
        if opd_tokens_one
        else opd_tokens_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"opd_tokens_one": opd_tokens_one},
    }
    return res


async def post_opd_tokens(
    request: Request,
    db: Session,
    raw_data: schemas.PostOpdTokens,
):
    visit_id: Union[int, float] = raw_data.visit_id
    patient_id: Union[int, float] = raw_data.patient_id
    facility_id: Union[int, float] = raw_data.facility_id
    token_number: str = raw_data.token_number
    department: str = raw_data.department
    doctor_id: Union[int, float] = raw_data.doctor_id
    priority_flag: str = raw_data.priority_flag
    status: str = raw_data.status
    estimated_wait_minutes: Union[int, float] = raw_data.estimated_wait_minutes
    sms_sent: Union[int, float] = raw_data.sms_sent
    token_issued_dt: str = convert_to_datetime(raw_data.token_issued_dt)
    called_dt: str = convert_to_datetime(raw_data.called_dt)
    completed_dt: str = convert_to_datetime(raw_data.completed_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "sms_sent": sms_sent,
        "visit_id": visit_id,
        "called_dt": called_dt,
        "doctor_id": doctor_id,
        "department": department,
        "patient_id": patient_id,
        "facility_id": facility_id,
        "completed_dt": completed_dt,
        "token_number": token_number,
        "created_at_dt": created_at_dt,
        "priority_flag": priority_flag,
        "token_issued_dt": token_issued_dt,
        "estimated_wait_minutes": estimated_wait_minutes,
    }
    new_opd_tokens = models.OpdTokens(**record_to_be_added)
    db.add(new_opd_tokens)
    db.commit()
    db.refresh(new_opd_tokens)
    opd_tokens_inserted_record = new_opd_tokens.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"opd_tokens_inserted_record": opd_tokens_inserted_record},
    }
    return res


async def put_opd_tokens_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOpdTokensId,
):
    id: str = raw_data.id
    visit_id: Union[int, float] = raw_data.visit_id
    patient_id: Union[int, float] = raw_data.patient_id
    facility_id: Union[int, float] = raw_data.facility_id
    token_number: str = raw_data.token_number
    department: str = raw_data.department
    doctor_id: Union[int, float] = raw_data.doctor_id
    priority_flag: str = raw_data.priority_flag
    status: str = raw_data.status
    estimated_wait_minutes: Union[int, float] = raw_data.estimated_wait_minutes
    sms_sent: Union[int, float] = raw_data.sms_sent
    token_issued_dt: str = convert_to_datetime(raw_data.token_issued_dt)
    called_dt: str = convert_to_datetime(raw_data.called_dt)
    completed_dt: str = convert_to_datetime(raw_data.completed_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.OpdTokens)
    query = query.filter(and_(models.OpdTokens.id == id))
    opd_tokens_edited_record = query.first()

    if opd_tokens_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "sms_sent": sms_sent,
            "visit_id": visit_id,
            "called_dt": called_dt,
            "doctor_id": doctor_id,
            "department": department,
            "patient_id": patient_id,
            "facility_id": facility_id,
            "completed_dt": completed_dt,
            "token_number": token_number,
            "created_at_dt": created_at_dt,
            "priority_flag": priority_flag,
            "token_issued_dt": token_issued_dt,
            "estimated_wait_minutes": estimated_wait_minutes,
        }.items():
            setattr(opd_tokens_edited_record, key, value)

        db.commit()

        db.refresh(opd_tokens_edited_record)

        opd_tokens_edited_record = (
            opd_tokens_edited_record.to_dict()
            if hasattr(opd_tokens_edited_record, "to_dict")
            else vars(opd_tokens_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"opd_tokens_edited_record": opd_tokens_edited_record},
    }
    return res


async def delete_opd_tokens_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OpdTokens)
    query = query.filter(and_(models.OpdTokens.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        opd_tokens_deleted = record_to_delete.to_dict()
    else:
        opd_tokens_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"opd_tokens_deleted": opd_tokens_deleted},
    }
    return res


async def get_duty_schedules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DutySchedules)
    query = query.filter(and_(models.DutySchedules.id == id))

    duty_schedules_one = query.first()

    duty_schedules_one = (
        (
            duty_schedules_one.to_dict()
            if hasattr(duty_schedules_one, "to_dict")
            else vars(duty_schedules_one)
        )
        if duty_schedules_one
        else duty_schedules_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"duty_schedules_one": duty_schedules_one},
    }
    return res


async def get_facilities(
    request: Request,
    db: Session,
):

    query = db.query(models.Facilities)

    facilities_all = query.all()
    facilities_all = (
        [new_data.to_dict() for new_data in facilities_all]
        if facilities_all
        else facilities_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"facilities_all": facilities_all},
    }
    return res


async def get_lab_tests(
    request: Request,
    db: Session,
):

    query = db.query(models.LabTests)

    lab_tests_all = query.all()
    lab_tests_all = (
        [new_data.to_dict() for new_data in lab_tests_all]
        if lab_tests_all
        else lab_tests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lab_tests_all": lab_tests_all},
    }
    return res


async def get_maintenance_requests(
    request: Request,
    db: Session,
):

    query = db.query(models.MaintenanceRequests)

    maintenance_requests_all = query.all()
    maintenance_requests_all = (
        [new_data.to_dict() for new_data in maintenance_requests_all]
        if maintenance_requests_all
        else maintenance_requests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"maintenance_requests_all": maintenance_requests_all},
    }
    return res


async def get_facility_schemes(
    request: Request,
    db: Session,
):

    query = db.query(models.FacilitySchemes)

    facility_schemes_all = query.all()
    facility_schemes_all = (
        [new_data.to_dict() for new_data in facility_schemes_all]
        if facility_schemes_all
        else facility_schemes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"facility_schemes_all": facility_schemes_all},
    }
    return res


async def get_facilities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Facilities)
    query = query.filter(and_(models.Facilities.id == id))

    facilities_one = query.first()

    facilities_one = (
        (
            facilities_one.to_dict()
            if hasattr(facilities_one, "to_dict")
            else vars(facilities_one)
        )
        if facilities_one
        else facilities_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"facilities_one": facilities_one},
    }
    return res


async def post_facilities(
    request: Request,
    db: Session,
    raw_data: schemas.PostFacilities,
):
    facility_name: str = raw_data.facility_name
    facility_type: str = raw_data.facility_type
    district: str = raw_data.district
    block: str = raw_data.block
    contact: str = raw_data.contact
    bed_capacity: Union[int, float] = raw_data.bed_capacity
    active_staff_count: Union[int, float] = raw_data.active_staff_count
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "block": block,
        "contact": contact,
        "district": district,
        "is_active": is_active,
        "bed_capacity": bed_capacity,
        "created_at_dt": created_at_dt,
        "facility_name": facility_name,
        "facility_type": facility_type,
        "updated_at_dt": updated_at_dt,
        "active_staff_count": active_staff_count,
    }
    new_facilities = models.Facilities(**record_to_be_added)
    db.add(new_facilities)
    db.commit()
    db.refresh(new_facilities)
    facilities_inserted_record = new_facilities.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"facilities_inserted_record": facilities_inserted_record},
    }
    return res


async def put_facilities_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFacilitiesId,
):
    id: str = raw_data.id
    facility_name: str = raw_data.facility_name
    facility_type: str = raw_data.facility_type
    district: str = raw_data.district
    block: str = raw_data.block
    contact: str = raw_data.contact
    bed_capacity: Union[int, float] = raw_data.bed_capacity
    active_staff_count: Union[int, float] = raw_data.active_staff_count
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Facilities)
    query = query.filter(and_(models.Facilities.id == id))
    facilities_edited_record = query.first()

    if facilities_edited_record:
        for key, value in {
            "id": id,
            "block": block,
            "contact": contact,
            "district": district,
            "is_active": is_active,
            "bed_capacity": bed_capacity,
            "created_at_dt": created_at_dt,
            "facility_name": facility_name,
            "facility_type": facility_type,
            "updated_at_dt": updated_at_dt,
            "active_staff_count": active_staff_count,
        }.items():
            setattr(facilities_edited_record, key, value)

        db.commit()

        db.refresh(facilities_edited_record)

        facilities_edited_record = (
            facilities_edited_record.to_dict()
            if hasattr(facilities_edited_record, "to_dict")
            else vars(facilities_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"facilities_edited_record": facilities_edited_record},
    }
    return res


async def delete_facilities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Facilities)
    query = query.filter(and_(models.Facilities.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        facilities_deleted = record_to_delete.to_dict()
    else:
        facilities_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"facilities_deleted": facilities_deleted},
    }
    return res


async def get_maintenance_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MaintenanceRequests)
    query = query.filter(and_(models.MaintenanceRequests.id == id))

    maintenance_requests_one = query.first()

    maintenance_requests_one = (
        (
            maintenance_requests_one.to_dict()
            if hasattr(maintenance_requests_one, "to_dict")
            else vars(maintenance_requests_one)
        )
        if maintenance_requests_one
        else maintenance_requests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"maintenance_requests_one": maintenance_requests_one},
    }
    return res


async def post_maintenance_requests(
    request: Request,
    db: Session,
    raw_data: schemas.PostMaintenanceRequests,
):
    equipment_id: Union[int, float] = raw_data.equipment_id
    facility_id: Union[int, float] = raw_data.facility_id
    reported_by_user_id: Union[int, float] = raw_data.reported_by_user_id
    issue_description: str = raw_data.issue_description
    priority: str = raw_data.priority
    status: str = raw_data.status
    resolved_by_user_id: Union[int, float] = raw_data.resolved_by_user_id
    reported_dt: str = convert_to_datetime(raw_data.reported_dt)
    resolved_dt: str = convert_to_datetime(raw_data.resolved_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "priority": priority,
        "facility_id": facility_id,
        "reported_dt": reported_dt,
        "resolved_dt": resolved_dt,
        "equipment_id": equipment_id,
        "created_at_dt": created_at_dt,
        "issue_description": issue_description,
        "reported_by_user_id": reported_by_user_id,
        "resolved_by_user_id": resolved_by_user_id,
    }
    new_maintenance_requests = models.MaintenanceRequests(**record_to_be_added)
    db.add(new_maintenance_requests)
    db.commit()
    db.refresh(new_maintenance_requests)
    maintenance_requests_inserted_record = new_maintenance_requests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "maintenance_requests_inserted_record": maintenance_requests_inserted_record
        },
    }
    return res


async def put_maintenance_requests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMaintenanceRequestsId,
):
    id: str = raw_data.id
    equipment_id: Union[int, float] = raw_data.equipment_id
    facility_id: Union[int, float] = raw_data.facility_id
    reported_by_user_id: Union[int, float] = raw_data.reported_by_user_id
    issue_description: str = raw_data.issue_description
    priority: str = raw_data.priority
    status: str = raw_data.status
    resolved_by_user_id: Union[int, float] = raw_data.resolved_by_user_id
    reported_dt: str = convert_to_datetime(raw_data.reported_dt)
    resolved_dt: str = convert_to_datetime(raw_data.resolved_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MaintenanceRequests)
    query = query.filter(and_(models.MaintenanceRequests.id == id))
    maintenance_requests_edited_record = query.first()

    if maintenance_requests_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "priority": priority,
            "facility_id": facility_id,
            "reported_dt": reported_dt,
            "resolved_dt": resolved_dt,
            "equipment_id": equipment_id,
            "created_at_dt": created_at_dt,
            "issue_description": issue_description,
            "reported_by_user_id": reported_by_user_id,
            "resolved_by_user_id": resolved_by_user_id,
        }.items():
            setattr(maintenance_requests_edited_record, key, value)

        db.commit()

        db.refresh(maintenance_requests_edited_record)

        maintenance_requests_edited_record = (
            maintenance_requests_edited_record.to_dict()
            if hasattr(maintenance_requests_edited_record, "to_dict")
            else vars(maintenance_requests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "maintenance_requests_edited_record": maintenance_requests_edited_record
        },
    }
    return res


async def delete_maintenance_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MaintenanceRequests)
    query = query.filter(and_(models.MaintenanceRequests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        maintenance_requests_deleted = record_to_delete.to_dict()
    else:
        maintenance_requests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"maintenance_requests_deleted": maintenance_requests_deleted},
    }
    return res


async def get_facility_schemes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FacilitySchemes)
    query = query.filter(and_(models.FacilitySchemes.id == id))

    facility_schemes_one = query.first()

    facility_schemes_one = (
        (
            facility_schemes_one.to_dict()
            if hasattr(facility_schemes_one, "to_dict")
            else vars(facility_schemes_one)
        )
        if facility_schemes_one
        else facility_schemes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"facility_schemes_one": facility_schemes_one},
    }
    return res


async def post_facility_schemes(
    request: Request,
    db: Session,
    raw_data: schemas.PostFacilitySchemes,
):
    facility_id: Union[int, float] = raw_data.facility_id
    scheme_id: Union[int, float] = raw_data.scheme_id
    empanelment_date: str = convert_to_datetime(raw_data.empanelment_date)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "scheme_id": scheme_id,
        "facility_id": facility_id,
        "created_at_dt": created_at_dt,
        "empanelment_date": empanelment_date,
    }
    new_facility_schemes = models.FacilitySchemes(**record_to_be_added)
    db.add(new_facility_schemes)
    db.commit()
    db.refresh(new_facility_schemes)
    facility_schemes_inserted_record = new_facility_schemes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"facility_schemes_inserted_record": facility_schemes_inserted_record},
    }
    return res


async def put_facility_schemes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFacilitySchemesId,
):
    id: str = raw_data.id
    facility_id: Union[int, float] = raw_data.facility_id
    scheme_id: Union[int, float] = raw_data.scheme_id
    empanelment_date: str = convert_to_datetime(raw_data.empanelment_date)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.FacilitySchemes)
    query = query.filter(and_(models.FacilitySchemes.id == id))
    facility_schemes_edited_record = query.first()

    if facility_schemes_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "scheme_id": scheme_id,
            "facility_id": facility_id,
            "created_at_dt": created_at_dt,
            "empanelment_date": empanelment_date,
        }.items():
            setattr(facility_schemes_edited_record, key, value)

        db.commit()

        db.refresh(facility_schemes_edited_record)

        facility_schemes_edited_record = (
            facility_schemes_edited_record.to_dict()
            if hasattr(facility_schemes_edited_record, "to_dict")
            else vars(facility_schemes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"facility_schemes_edited_record": facility_schemes_edited_record},
    }
    return res


async def delete_facility_schemes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FacilitySchemes)
    query = query.filter(and_(models.FacilitySchemes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        facility_schemes_deleted = record_to_delete.to_dict()
    else:
        facility_schemes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"facility_schemes_deleted": facility_schemes_deleted},
    }
    return res


async def get_wards(
    request: Request,
    db: Session,
):

    query = db.query(models.Wards)

    wards_all = query.all()
    wards_all = (
        [new_data.to_dict() for new_data in wards_all] if wards_all else wards_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wards_all": wards_all},
    }
    return res


async def put_duty_schedules_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDutySchedulesId,
):
    id: str = raw_data.id
    staff_id: Union[int, float] = raw_data.staff_id
    facility_id: Union[int, float] = raw_data.facility_id
    schedule_date: str = convert_to_datetime(raw_data.schedule_date)
    shift: str = raw_data.shift
    department: str = raw_data.department
    notes: str = raw_data.notes
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DutySchedules)
    query = query.filter(and_(models.DutySchedules.id == id))
    duty_schedules_edited_record = query.first()

    if duty_schedules_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "shift": shift,
            "staff_id": staff_id,
            "department": department,
            "facility_id": facility_id,
            "created_at_dt": created_at_dt,
            "schedule_date": schedule_date,
            "created_by_user_id": created_by_user_id,
        }.items():
            setattr(duty_schedules_edited_record, key, value)

        db.commit()

        db.refresh(duty_schedules_edited_record)

        duty_schedules_edited_record = (
            duty_schedules_edited_record.to_dict()
            if hasattr(duty_schedules_edited_record, "to_dict")
            else vars(duty_schedules_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"duty_schedules_edited_record": duty_schedules_edited_record},
    }
    return res


async def delete_duty_schedules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DutySchedules)
    query = query.filter(and_(models.DutySchedules.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        duty_schedules_deleted = record_to_delete.to_dict()
    else:
        duty_schedules_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"duty_schedules_deleted": duty_schedules_deleted},
    }
    return res


async def get_lab_tests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LabTests)
    query = query.filter(and_(models.LabTests.id == id))

    lab_tests_one = query.first()

    lab_tests_one = (
        (
            lab_tests_one.to_dict()
            if hasattr(lab_tests_one, "to_dict")
            else vars(lab_tests_one)
        )
        if lab_tests_one
        else lab_tests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lab_tests_one": lab_tests_one},
    }
    return res


async def post_lab_tests(
    request: Request,
    db: Session,
    raw_data: schemas.PostLabTests,
):
    visit_id: Union[int, float] = raw_data.visit_id
    patient_id: Union[int, float] = raw_data.patient_id
    facility_id: Union[int, float] = raw_data.facility_id
    ordered_by_doctor_id: Union[int, float] = raw_data.ordered_by_doctor_id
    test_name: str = raw_data.test_name
    test_code: str = raw_data.test_code
    status: str = raw_data.status
    result_value: str = raw_data.result_value
    result_unit: str = raw_data.result_unit
    reference_range: str = raw_data.reference_range
    is_abnormal: Union[int, float] = raw_data.is_abnormal
    ordered_dt: str = convert_to_datetime(raw_data.ordered_dt)
    resulted_dt: str = convert_to_datetime(raw_data.resulted_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "visit_id": visit_id,
        "test_code": test_code,
        "test_name": test_name,
        "ordered_dt": ordered_dt,
        "patient_id": patient_id,
        "facility_id": facility_id,
        "is_abnormal": is_abnormal,
        "result_unit": result_unit,
        "resulted_dt": resulted_dt,
        "result_value": result_value,
        "created_at_dt": created_at_dt,
        "reference_range": reference_range,
        "ordered_by_doctor_id": ordered_by_doctor_id,
    }
    new_lab_tests = models.LabTests(**record_to_be_added)
    db.add(new_lab_tests)
    db.commit()
    db.refresh(new_lab_tests)
    lab_tests_inserted_record = new_lab_tests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lab_tests_inserted_record": lab_tests_inserted_record},
    }
    return res


async def put_lab_tests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLabTestsId,
):
    id: str = raw_data.id
    visit_id: Union[int, float] = raw_data.visit_id
    patient_id: Union[int, float] = raw_data.patient_id
    facility_id: Union[int, float] = raw_data.facility_id
    ordered_by_doctor_id: Union[int, float] = raw_data.ordered_by_doctor_id
    test_name: str = raw_data.test_name
    test_code: str = raw_data.test_code
    status: str = raw_data.status
    result_value: str = raw_data.result_value
    result_unit: str = raw_data.result_unit
    reference_range: str = raw_data.reference_range
    is_abnormal: Union[int, float] = raw_data.is_abnormal
    ordered_dt: str = convert_to_datetime(raw_data.ordered_dt)
    resulted_dt: str = convert_to_datetime(raw_data.resulted_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.LabTests)
    query = query.filter(and_(models.LabTests.id == id))
    lab_tests_edited_record = query.first()

    if lab_tests_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "visit_id": visit_id,
            "test_code": test_code,
            "test_name": test_name,
            "ordered_dt": ordered_dt,
            "patient_id": patient_id,
            "facility_id": facility_id,
            "is_abnormal": is_abnormal,
            "result_unit": result_unit,
            "resulted_dt": resulted_dt,
            "result_value": result_value,
            "created_at_dt": created_at_dt,
            "reference_range": reference_range,
            "ordered_by_doctor_id": ordered_by_doctor_id,
        }.items():
            setattr(lab_tests_edited_record, key, value)

        db.commit()

        db.refresh(lab_tests_edited_record)

        lab_tests_edited_record = (
            lab_tests_edited_record.to_dict()
            if hasattr(lab_tests_edited_record, "to_dict")
            else vars(lab_tests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lab_tests_edited_record": lab_tests_edited_record},
    }
    return res


async def delete_lab_tests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LabTests)
    query = query.filter(and_(models.LabTests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        lab_tests_deleted = record_to_delete.to_dict()
    else:
        lab_tests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lab_tests_deleted": lab_tests_deleted},
    }
    return res


async def get_staff_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StaffMembers)
    query = query.filter(and_(models.StaffMembers.id == id))

    staff_members_one = query.first()

    staff_members_one = (
        (
            staff_members_one.to_dict()
            if hasattr(staff_members_one, "to_dict")
            else vars(staff_members_one)
        )
        if staff_members_one
        else staff_members_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_members_one": staff_members_one},
    }
    return res


async def post_staff_members(
    request: Request,
    db: Session,
    raw_data: schemas.PostStaffMembers,
):
    user_id: Union[int, float] = raw_data.user_id
    facility_id: Union[int, float] = raw_data.facility_id
    employee_code: str = raw_data.employee_code
    full_name: str = raw_data.full_name
    designation: str = raw_data.designation
    department: str = raw_data.department
    specialization: str = raw_data.specialization
    mobile: str = raw_data.mobile
    email: str = raw_data.email
    date_of_joining: str = raw_data.date_of_joining
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "email": email,
        "mobile": mobile,
        "user_id": user_id,
        "full_name": full_name,
        "is_active": is_active,
        "department": department,
        "designation": designation,
        "facility_id": facility_id,
        "created_at_dt": created_at_dt,
        "employee_code": employee_code,
        "updated_at_dt": updated_at_dt,
        "specialization": specialization,
        "date_of_joining": date_of_joining,
    }
    new_staff_members = models.StaffMembers(**record_to_be_added)
    db.add(new_staff_members)
    db.commit()
    db.refresh(new_staff_members)
    staff_members_inserted_record = new_staff_members.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_members_inserted_record": staff_members_inserted_record},
    }
    return res


async def put_staff_members_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStaffMembersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    facility_id: Union[int, float] = raw_data.facility_id
    employee_code: str = raw_data.employee_code
    full_name: str = raw_data.full_name
    designation: str = raw_data.designation
    department: str = raw_data.department
    specialization: str = raw_data.specialization
    mobile: str = raw_data.mobile
    email: str = raw_data.email
    date_of_joining: str = raw_data.date_of_joining
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.StaffMembers)
    query = query.filter(and_(models.StaffMembers.id == id))
    staff_members_edited_record = query.first()

    if staff_members_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "mobile": mobile,
            "user_id": user_id,
            "full_name": full_name,
            "is_active": is_active,
            "department": department,
            "designation": designation,
            "facility_id": facility_id,
            "created_at_dt": created_at_dt,
            "employee_code": employee_code,
            "updated_at_dt": updated_at_dt,
            "specialization": specialization,
            "date_of_joining": date_of_joining,
        }.items():
            setattr(staff_members_edited_record, key, value)

        db.commit()

        db.refresh(staff_members_edited_record)

        staff_members_edited_record = (
            staff_members_edited_record.to_dict()
            if hasattr(staff_members_edited_record, "to_dict")
            else vars(staff_members_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_members_edited_record": staff_members_edited_record},
    }
    return res


async def delete_staff_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StaffMembers)
    query = query.filter(and_(models.StaffMembers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        staff_members_deleted = record_to_delete.to_dict()
    else:
        staff_members_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_members_deleted": staff_members_deleted},
    }
    return res


async def get_scheme_enrollments(
    request: Request,
    db: Session,
):

    query = db.query(models.SchemeEnrollments)

    scheme_enrollments_all = query.all()
    scheme_enrollments_all = (
        [new_data.to_dict() for new_data in scheme_enrollments_all]
        if scheme_enrollments_all
        else scheme_enrollments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scheme_enrollments_all": scheme_enrollments_all},
    }
    return res


async def get_scheme_enrollments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SchemeEnrollments)
    query = query.filter(and_(models.SchemeEnrollments.id == id))

    scheme_enrollments_one = query.first()

    scheme_enrollments_one = (
        (
            scheme_enrollments_one.to_dict()
            if hasattr(scheme_enrollments_one, "to_dict")
            else vars(scheme_enrollments_one)
        )
        if scheme_enrollments_one
        else scheme_enrollments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scheme_enrollments_one": scheme_enrollments_one},
    }
    return res


async def post_scheme_enrollments(
    request: Request,
    db: Session,
    raw_data: schemas.PostSchemeEnrollments,
):
    patient_id: Union[int, float] = raw_data.patient_id
    scheme_id: Union[int, float] = raw_data.scheme_id
    enrollment_number: str = raw_data.enrollment_number
    enrollment_date: str = convert_to_datetime(raw_data.enrollment_date)
    expiry_date: str = convert_to_datetime(raw_data.expiry_date)
    benefit_limit: float = raw_data.benefit_limit
    utilized_amount: float = raw_data.utilized_amount
    claim_status: str = raw_data.claim_status
    verified_by_user_id: Union[int, float] = raw_data.verified_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "scheme_id": scheme_id,
        "patient_id": patient_id,
        "expiry_date": expiry_date,
        "claim_status": claim_status,
        "benefit_limit": benefit_limit,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "enrollment_date": enrollment_date,
        "utilized_amount": utilized_amount,
        "enrollment_number": enrollment_number,
        "verified_by_user_id": verified_by_user_id,
    }
    new_scheme_enrollments = models.SchemeEnrollments(**record_to_be_added)
    db.add(new_scheme_enrollments)
    db.commit()
    db.refresh(new_scheme_enrollments)
    scheme_enrollments_inserted_record = new_scheme_enrollments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "scheme_enrollments_inserted_record": scheme_enrollments_inserted_record
        },
    }
    return res


async def put_scheme_enrollments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSchemeEnrollmentsId,
):
    id: str = raw_data.id
    patient_id: Union[int, float] = raw_data.patient_id
    scheme_id: Union[int, float] = raw_data.scheme_id
    enrollment_number: str = raw_data.enrollment_number
    enrollment_date: str = convert_to_datetime(raw_data.enrollment_date)
    expiry_date: str = convert_to_datetime(raw_data.expiry_date)
    benefit_limit: float = raw_data.benefit_limit
    utilized_amount: float = raw_data.utilized_amount
    claim_status: str = raw_data.claim_status
    verified_by_user_id: Union[int, float] = raw_data.verified_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SchemeEnrollments)
    query = query.filter(and_(models.SchemeEnrollments.id == id))
    scheme_enrollments_edited_record = query.first()

    if scheme_enrollments_edited_record:
        for key, value in {
            "id": id,
            "scheme_id": scheme_id,
            "patient_id": patient_id,
            "expiry_date": expiry_date,
            "claim_status": claim_status,
            "benefit_limit": benefit_limit,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "enrollment_date": enrollment_date,
            "utilized_amount": utilized_amount,
            "enrollment_number": enrollment_number,
            "verified_by_user_id": verified_by_user_id,
        }.items():
            setattr(scheme_enrollments_edited_record, key, value)

        db.commit()

        db.refresh(scheme_enrollments_edited_record)

        scheme_enrollments_edited_record = (
            scheme_enrollments_edited_record.to_dict()
            if hasattr(scheme_enrollments_edited_record, "to_dict")
            else vars(scheme_enrollments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scheme_enrollments_edited_record": scheme_enrollments_edited_record},
    }
    return res


async def delete_scheme_enrollments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SchemeEnrollments)
    query = query.filter(and_(models.SchemeEnrollments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        scheme_enrollments_deleted = record_to_delete.to_dict()
    else:
        scheme_enrollments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scheme_enrollments_deleted": scheme_enrollments_deleted},
    }
    return res


async def get_report_templates(
    request: Request,
    db: Session,
):

    query = db.query(models.ReportTemplates)

    report_templates_all = query.all()
    report_templates_all = (
        [new_data.to_dict() for new_data in report_templates_all]
        if report_templates_all
        else report_templates_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_templates_all": report_templates_all},
    }
    return res


async def get_report_templates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReportTemplates)
    query = query.filter(and_(models.ReportTemplates.id == id))

    report_templates_one = query.first()

    report_templates_one = (
        (
            report_templates_one.to_dict()
            if hasattr(report_templates_one, "to_dict")
            else vars(report_templates_one)
        )
        if report_templates_one
        else report_templates_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_templates_one": report_templates_one},
    }
    return res


async def post_report_templates(
    request: Request,
    db: Session,
    raw_data: schemas.PostReportTemplates,
):
    template_name: str = raw_data.template_name
    report_type: str = raw_data.report_type
    description: str = raw_data.description
    query_config: str = raw_data.query_config
    is_system_template: Union[int, float] = raw_data.is_system_template
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "description": description,
        "report_type": report_type,
        "query_config": query_config,
        "created_at_dt": created_at_dt,
        "template_name": template_name,
        "updated_at_dt": updated_at_dt,
        "created_by_user_id": created_by_user_id,
        "is_system_template": is_system_template,
    }
    new_report_templates = models.ReportTemplates(**record_to_be_added)
    db.add(new_report_templates)
    db.commit()
    db.refresh(new_report_templates)
    report_templates_inserted_record = new_report_templates.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_templates_inserted_record": report_templates_inserted_record},
    }
    return res


async def get_wards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Wards)
    query = query.filter(and_(models.Wards.id == id))

    wards_one = query.first()

    wards_one = (
        (wards_one.to_dict() if hasattr(wards_one, "to_dict") else vars(wards_one))
        if wards_one
        else wards_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wards_one": wards_one},
    }
    return res


async def put_report_templates_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReportTemplatesId,
):
    id: str = raw_data.id
    template_name: str = raw_data.template_name
    report_type: str = raw_data.report_type
    description: str = raw_data.description
    query_config: str = raw_data.query_config
    is_system_template: Union[int, float] = raw_data.is_system_template
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ReportTemplates)
    query = query.filter(and_(models.ReportTemplates.id == id))
    report_templates_edited_record = query.first()

    if report_templates_edited_record:
        for key, value in {
            "id": id,
            "description": description,
            "report_type": report_type,
            "query_config": query_config,
            "created_at_dt": created_at_dt,
            "template_name": template_name,
            "updated_at_dt": updated_at_dt,
            "created_by_user_id": created_by_user_id,
            "is_system_template": is_system_template,
        }.items():
            setattr(report_templates_edited_record, key, value)

        db.commit()

        db.refresh(report_templates_edited_record)

        report_templates_edited_record = (
            report_templates_edited_record.to_dict()
            if hasattr(report_templates_edited_record, "to_dict")
            else vars(report_templates_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_templates_edited_record": report_templates_edited_record},
    }
    return res


async def delete_report_templates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReportTemplates)
    query = query.filter(and_(models.ReportTemplates.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        report_templates_deleted = record_to_delete.to_dict()
    else:
        report_templates_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_templates_deleted": report_templates_deleted},
    }
    return res


async def post_visits(
    request: Request,
    db: Session,
    raw_data: schemas.PostVisits,
):
    patient_id: Union[int, float] = raw_data.patient_id
    facility_id: Union[int, float] = raw_data.facility_id
    visit_type: str = raw_data.visit_type
    status: str = raw_data.status
    attending_doctor_id: Union[int, float] = raw_data.attending_doctor_id
    department: str = raw_data.department
    chief_complaint: str = raw_data.chief_complaint
    diagnosis_notes: str = raw_data.diagnosis_notes
    referral_facility_id: Union[int, float] = raw_data.referral_facility_id
    visit_date_dt: str = convert_to_datetime(raw_data.visit_date_dt)
    discharge_dt: str = convert_to_datetime(raw_data.discharge_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "department": department,
        "patient_id": patient_id,
        "visit_type": visit_type,
        "facility_id": facility_id,
        "discharge_dt": discharge_dt,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "visit_date_dt": visit_date_dt,
        "chief_complaint": chief_complaint,
        "diagnosis_notes": diagnosis_notes,
        "attending_doctor_id": attending_doctor_id,
        "referral_facility_id": referral_facility_id,
    }
    new_visits = models.Visits(**record_to_be_added)
    db.add(new_visits)
    db.commit()
    db.refresh(new_visits)
    visits_inserted_record = new_visits.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"visits_inserted_record": visits_inserted_record},
    }
    return res


async def put_visits_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVisitsId,
):
    id: str = raw_data.id
    patient_id: Union[int, float] = raw_data.patient_id
    facility_id: Union[int, float] = raw_data.facility_id
    visit_type: str = raw_data.visit_type
    status: str = raw_data.status
    attending_doctor_id: Union[int, float] = raw_data.attending_doctor_id
    department: str = raw_data.department
    chief_complaint: str = raw_data.chief_complaint
    diagnosis_notes: str = raw_data.diagnosis_notes
    referral_facility_id: Union[int, float] = raw_data.referral_facility_id
    visit_date_dt: str = convert_to_datetime(raw_data.visit_date_dt)
    discharge_dt: str = convert_to_datetime(raw_data.discharge_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Visits)
    query = query.filter(and_(models.Visits.id == id))
    visits_edited_record = query.first()

    if visits_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "department": department,
            "patient_id": patient_id,
            "visit_type": visit_type,
            "facility_id": facility_id,
            "discharge_dt": discharge_dt,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "visit_date_dt": visit_date_dt,
            "chief_complaint": chief_complaint,
            "diagnosis_notes": diagnosis_notes,
            "attending_doctor_id": attending_doctor_id,
            "referral_facility_id": referral_facility_id,
        }.items():
            setattr(visits_edited_record, key, value)

        db.commit()

        db.refresh(visits_edited_record)

        visits_edited_record = (
            visits_edited_record.to_dict()
            if hasattr(visits_edited_record, "to_dict")
            else vars(visits_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"visits_edited_record": visits_edited_record},
    }
    return res


async def delete_visits_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Visits)
    query = query.filter(and_(models.Visits.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        visits_deleted = record_to_delete.to_dict()
    else:
        visits_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"visits_deleted": visits_deleted},
    }
    return res


async def post_wards(
    request: Request,
    db: Session,
    raw_data: schemas.PostWards,
):
    facility_id: Union[int, float] = raw_data.facility_id
    ward_name: str = raw_data.ward_name
    ward_type: str = raw_data.ward_type
    total_beds: Union[int, float] = raw_data.total_beds
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "ward_name": ward_name,
        "ward_type": ward_type,
        "total_beds": total_beds,
        "facility_id": facility_id,
        "created_at_dt": created_at_dt,
    }
    new_wards = models.Wards(**record_to_be_added)
    db.add(new_wards)
    db.commit()
    db.refresh(new_wards)
    wards_inserted_record = new_wards.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wards_inserted_record": wards_inserted_record},
    }
    return res


async def put_wards_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWardsId,
):
    id: str = raw_data.id
    facility_id: Union[int, float] = raw_data.facility_id
    ward_name: str = raw_data.ward_name
    ward_type: str = raw_data.ward_type
    total_beds: Union[int, float] = raw_data.total_beds
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Wards)
    query = query.filter(and_(models.Wards.id == id))
    wards_edited_record = query.first()

    if wards_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "ward_name": ward_name,
            "ward_type": ward_type,
            "total_beds": total_beds,
            "facility_id": facility_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(wards_edited_record, key, value)

        db.commit()

        db.refresh(wards_edited_record)

        wards_edited_record = (
            wards_edited_record.to_dict()
            if hasattr(wards_edited_record, "to_dict")
            else vars(wards_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wards_edited_record": wards_edited_record},
    }
    return res


async def delete_wards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Wards)
    query = query.filter(and_(models.Wards.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        wards_deleted = record_to_delete.to_dict()
    else:
        wards_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wards_deleted": wards_deleted},
    }
    return res


async def put_scheduled_reports_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutScheduledReportsId,
):
    id: str = raw_data.id
    template_id: Union[int, float] = raw_data.template_id
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    frequency: str = raw_data.frequency
    next_run_dt: str = convert_to_datetime(raw_data.next_run_dt)
    last_run_dt: str = convert_to_datetime(raw_data.last_run_dt)
    delivery_emails: str = raw_data.delivery_emails
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ScheduledReports)
    query = query.filter(and_(models.ScheduledReports.id == id))
    scheduled_reports_edited_record = query.first()

    if scheduled_reports_edited_record:
        for key, value in {
            "id": id,
            "frequency": frequency,
            "is_active": is_active,
            "last_run_dt": last_run_dt,
            "next_run_dt": next_run_dt,
            "template_id": template_id,
            "created_at_dt": created_at_dt,
            "delivery_emails": delivery_emails,
            "created_by_user_id": created_by_user_id,
        }.items():
            setattr(scheduled_reports_edited_record, key, value)

        db.commit()

        db.refresh(scheduled_reports_edited_record)

        scheduled_reports_edited_record = (
            scheduled_reports_edited_record.to_dict()
            if hasattr(scheduled_reports_edited_record, "to_dict")
            else vars(scheduled_reports_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scheduled_reports_edited_record": scheduled_reports_edited_record},
    }
    return res


async def get_user_facility_access(
    request: Request,
    db: Session,
):

    query = db.query(models.UserFacilityAccess)

    user_facility_access_all = query.all()
    user_facility_access_all = (
        [new_data.to_dict() for new_data in user_facility_access_all]
        if user_facility_access_all
        else user_facility_access_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_facility_access_all": user_facility_access_all},
    }
    return res


async def delete_scheduled_reports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ScheduledReports)
    query = query.filter(and_(models.ScheduledReports.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        scheduled_reports_deleted = record_to_delete.to_dict()
    else:
        scheduled_reports_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scheduled_reports_deleted": scheduled_reports_deleted},
    }
    return res


async def get_user_facility_access_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserFacilityAccess)
    query = query.filter(and_(models.UserFacilityAccess.id == id))

    user_facility_access_one = query.first()

    user_facility_access_one = (
        (
            user_facility_access_one.to_dict()
            if hasattr(user_facility_access_one, "to_dict")
            else vars(user_facility_access_one)
        )
        if user_facility_access_one
        else user_facility_access_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_facility_access_one": user_facility_access_one},
    }
    return res


async def put_user_facility_access_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserFacilityAccessId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    facility_id: Union[int, float] = raw_data.facility_id
    access_level: str = raw_data.access_level
    granted_by_user_id: Union[int, float] = raw_data.granted_by_user_id
    granted_dt: str = convert_to_datetime(raw_data.granted_dt)
    revoked_dt: str = convert_to_datetime(raw_data.revoked_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserFacilityAccess)
    query = query.filter(and_(models.UserFacilityAccess.id == id))
    user_facility_access_edited_record = query.first()

    if user_facility_access_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_active": is_active,
            "granted_dt": granted_dt,
            "revoked_dt": revoked_dt,
            "facility_id": facility_id,
            "access_level": access_level,
            "created_at_dt": created_at_dt,
            "granted_by_user_id": granted_by_user_id,
        }.items():
            setattr(user_facility_access_edited_record, key, value)

        db.commit()

        db.refresh(user_facility_access_edited_record)

        user_facility_access_edited_record = (
            user_facility_access_edited_record.to_dict()
            if hasattr(user_facility_access_edited_record, "to_dict")
            else vars(user_facility_access_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_facility_access_edited_record": user_facility_access_edited_record
        },
    }
    return res


async def delete_user_facility_access_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserFacilityAccess)
    query = query.filter(and_(models.UserFacilityAccess.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_facility_access_deleted = record_to_delete.to_dict()
    else:
        user_facility_access_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_facility_access_deleted": user_facility_access_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res
