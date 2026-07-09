"""Admin Ops: oversight, KYC, vendors, users, disputes."""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from core import db, new_id, now_iso, strip_id, require_admin

router = APIRouter(prefix="/admin", tags=["admin"])


class KycDecision(BaseModel):
    decision: str  # approved | rejected
    note: Optional[str] = None


class ActiveBody(BaseModel):
    is_active: bool


class ResolveBody(BaseModel):
    resolution: str


@router.get("/oversight")
async def oversight(admin: dict = Depends(require_admin)):
    users_count = await db.users.count_documents({})
    vendors_total = await db.vendors.count_documents({})
    kyc_pending = await db.vendors.count_documents({"kyc_status": "pending"})
    vendors_live = await db.vendors.count_documents({"kyc_status": "approved", "is_active": True})
    orders_total = await db.orders.count_documents({})
    orders_active = await db.orders.count_documents({"status": {"$in": ["placed", "accepted", "picking", "ready", "out_for_delivery"]}})
    bookings_total = await db.bookings.count_documents({})
    bookings_active = await db.bookings.count_documents({"status": {"$in": ["requested", "accepted", "en_route", "in_progress"]}})
    disputes_open = await db.disputes.count_documents({"status": "open"})
    delivered = await db.orders.find({"status": "delivered"}).to_list(5000)
    completed = await db.bookings.find({"status": "completed"}).to_list(5000)
    gmv = round(sum(o["total"] for o in delivered) + sum(b["price"] for b in completed), 2)
    recent_orders = await db.orders.find().sort("created_at", -1).limit(8).to_list(8)
    recent_bookings = await db.bookings.find().sort("created_at", -1).limit(8).to_list(8)
    return {
        "users": users_count, "vendors_total": vendors_total, "kyc_pending": kyc_pending,
        "vendors_live": vendors_live, "orders_total": orders_total, "orders_active": orders_active,
        "bookings_total": bookings_total, "bookings_active": bookings_active,
        "disputes_open": disputes_open, "gmv": gmv,
        "recent_orders": strip_id(recent_orders), "recent_bookings": strip_id(recent_bookings),
    }


@router.get("/kyc")
async def kyc_queue(status: str = "pending", admin: dict = Depends(require_admin)):
    docs = await db.vendors.find({"kyc_status": status}).sort("created_at", -1).to_list(200)
    return strip_id(docs)


@router.patch("/kyc/{vendor_id}")
async def kyc_decide(vendor_id: str, body: KycDecision, admin: dict = Depends(require_admin)):
    if body.decision not in ("approved", "rejected"):
        raise HTTPException(status_code=400, detail="decision must be approved or rejected")
    vendor = await db.vendors.find_one({"id": vendor_id})
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    await db.vendors.update_one({"id": vendor_id}, {"$set": {
        "kyc_status": body.decision,
        "kyc.decided_at": now_iso(),
        "kyc.decision_note": body.note,
    }})
    await db.audit_log.insert_one({"id": new_id(), "action": f"kyc_{body.decision}", "vendor_id": vendor_id,
                                   "by": admin["id"], "note": body.note, "at": now_iso()})
    updated = await db.vendors.find_one({"id": vendor_id})
    return strip_id(updated)


@router.get("/vendors")
async def all_vendors(type: Optional[str] = None, admin: dict = Depends(require_admin)):
    q = {"type": type} if type else {}
    docs = await db.vendors.find(q).sort("created_at", -1).to_list(500)
    return strip_id(docs)


@router.patch("/vendors/{vendor_id}/active")
async def toggle_vendor(vendor_id: str, body: ActiveBody, admin: dict = Depends(require_admin)):
    vendor = await db.vendors.find_one({"id": vendor_id})
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    await db.vendors.update_one({"id": vendor_id}, {"$set": {"is_active": body.is_active}})
    await db.audit_log.insert_one({"id": new_id(), "action": "vendor_active" if body.is_active else "vendor_deactivated",
                                   "vendor_id": vendor_id, "by": admin["id"], "at": now_iso()})
    updated = await db.vendors.find_one({"id": vendor_id})
    return strip_id(updated)


@router.get("/users")
async def all_users(admin: dict = Depends(require_admin)):
    docs = await db.users.find().sort("created_at", -1).to_list(500)
    out = []
    for u in strip_id(docs):
        u.pop("password_hash", None)
        out.append(u)
    return out


@router.get("/orders")
async def all_orders(status: Optional[str] = None, admin: dict = Depends(require_admin)):
    q = {"status": status} if status else {}
    docs = await db.orders.find(q).sort("created_at", -1).to_list(300)
    return strip_id(docs)


@router.get("/bookings")
async def all_bookings(status: Optional[str] = None, admin: dict = Depends(require_admin)):
    q = {"status": status} if status else {}
    docs = await db.bookings.find(q).sort("created_at", -1).to_list(300)
    return strip_id(docs)


@router.get("/disputes")
async def all_disputes(status: Optional[str] = None, admin: dict = Depends(require_admin)):
    q = {"status": status} if status else {}
    docs = await db.disputes.find(q).sort("created_at", -1).to_list(200)
    return strip_id(docs)


@router.patch("/disputes/{dispute_id}/resolve")
async def resolve_dispute(dispute_id: str, body: ResolveBody, admin: dict = Depends(require_admin)):
    dispute = await db.disputes.find_one({"id": dispute_id})
    if not dispute:
        raise HTTPException(status_code=404, detail="Dispute not found")
    if dispute["status"] != "open":
        raise HTTPException(status_code=400, detail="Dispute already resolved")
    await db.disputes.update_one({"id": dispute_id}, {"$set": {
        "status": "resolved", "resolution": body.resolution, "resolved_at": now_iso(),
    }})
    await db.audit_log.insert_one({"id": new_id(), "action": "dispute_resolved", "dispute_id": dispute_id,
                                   "by": admin["id"], "at": now_iso()})
    updated = await db.disputes.find_one({"id": dispute_id})
    return strip_id(updated)


@router.get("/audit")
async def audit_log(admin: dict = Depends(require_admin)):
    docs = await db.audit_log.find().sort("at", -1).limit(100).to_list(100)
    return strip_id(docs)
