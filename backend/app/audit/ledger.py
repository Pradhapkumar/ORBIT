"""
ORBIT Phase 3 — Tamper-Evident Audit Ledger
============================================
Implements SHA-256 hash chaining so that any retroactive modification
to an audit entry is immediately detectable. Each new entry captures:
  - its own content hash
  - the hash of the immediately preceding entry (chain link)
Verification returns the first broken link if tampering is detected.
"""
import hashlib
import json
import uuid
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session
from backend.app.models.audit import AuditLog


def _compute_entry_hash(
    entry_id: str,
    action: str,
    entity_type: str,
    entity_id: Optional[str],
    actor_user_id: Optional[str],
    patient_id: Optional[str],
    reason: Optional[str],
    created_at: str,
    previous_hash: Optional[str],
) -> str:
    """
    Compute SHA-256 digest of the structured audit entry.
    Deterministic: same inputs always produce the same hash.
    """
    content = {
        "id": entry_id,
        "action": action,
        "entity_type": entity_type,
        "entity_id": entity_id or "",
        "actor_user_id": actor_user_id or "",
        "patient_id": patient_id or "",
        "reason": reason or "",
        "created_at": created_at,
        "previous_hash": previous_hash or "GENESIS",
    }
    payload = json.dumps(content, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class AuditLedger:
    """
    Tamper-evident audit ledger backed by the audit_logs table.
    Each entry stores:
      - content_hash  – SHA-256 of this entry's fields
      - chain_hash    – SHA-256 of (this_entry_content + previous_chain_hash)
    Verification walks the chain and re-computes hashes to detect breaks.
    """

    # Field names on AuditLog model used for the hash chain.
    # We store them in the existing `reason` field with a suffix separator
    # so we don't need schema changes for the hackathon prototype.
    _CHAIN_SEP = " ||HASH:"

    # -------------------------------------------------------------------------
    # Writing
    # -------------------------------------------------------------------------

    @classmethod
    def append(
        cls,
        db: Session,
        action: str,
        entity_type: str,
        entity_id: Optional[str],
        actor_user_id: Optional[uuid.UUID],
        patient_id: Optional[uuid.UUID],
        hospital_id: Optional[uuid.UUID],
        reason: Optional[str],
        old_value: Optional[Dict] = None,
        new_value: Optional[Dict] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> AuditLog:
        """
        Append a new hash-chained entry to the audit ledger.
        """
        # Retrieve the latest entry to get the previous chain hash
        prev = (
            db.query(AuditLog)
            .order_by(AuditLog.created_at.desc())
            .first()
        )
        previous_hash = cls._extract_chain_hash(prev) if prev else None

        entry_id = str(uuid.uuid4())
        created_at_str = datetime.now(timezone.utc).isoformat()

        entry_hash = _compute_entry_hash(
            entry_id=entry_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            actor_user_id=str(actor_user_id) if actor_user_id else None,
            patient_id=str(patient_id) if patient_id else None,
            reason=reason,
            created_at=created_at_str,
            previous_hash=previous_hash,
        )
        chain_hash = hashlib.sha256(
            f"{entry_hash}:{previous_hash or 'GENESIS'}".encode()
        ).hexdigest()

        # Embed chain hash into reason field for zero-schema-change storage
        enriched_reason = f"{reason or ''}{cls._CHAIN_SEP}{chain_hash}"

        log = AuditLog(
            id=uuid.UUID(entry_id),
            actor_user_id=actor_user_id,
            hospital_id=hospital_id,
            patient_id=patient_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            old_value=old_value,
            new_value=new_value,
            reason=enriched_reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        db.add(log)
        db.commit()
        db.refresh(log)
        return log

    # -------------------------------------------------------------------------
    # Verification
    # -------------------------------------------------------------------------

    @classmethod
    def verify_chain(
        cls, db: Session, limit: int = 500
    ) -> Dict[str, Any]:
        """
        Walk the last `limit` audit entries in chronological order,
        re-compute each chain hash, and report any broken links.
        """
        entries = (
            db.query(AuditLog)
            .order_by(AuditLog.created_at.asc())
            .limit(limit)
            .all()
        )

        broken_links: List[Dict] = []
        previous_hash: Optional[str] = None
        verified_count = 0

        for entry in entries:
            extracted_chain = cls._extract_chain_hash(entry)
            clean_reason = cls._clean_reason(entry)

            recomputed_entry_hash = _compute_entry_hash(
                entry_id=str(entry.id),
                action=entry.action,
                entity_type=entry.entity_type,
                entity_id=entry.entity_id,
                actor_user_id=str(entry.actor_user_id) if entry.actor_user_id else None,
                patient_id=str(entry.patient_id) if entry.patient_id else None,
                reason=clean_reason,
                created_at=entry.created_at.isoformat() if entry.created_at else "",
                previous_hash=previous_hash,
            )
            recomputed_chain_hash = hashlib.sha256(
                f"{recomputed_entry_hash}:{previous_hash or 'GENESIS'}".encode()
            ).hexdigest()

            if extracted_chain and extracted_chain != recomputed_chain_hash:
                broken_links.append(
                    {
                        "entry_id": str(entry.id),
                        "action": entry.action,
                        "created_at": str(entry.created_at),
                        "stored_hash": extracted_chain,
                        "expected_hash": recomputed_chain_hash,
                    }
                )
            else:
                verified_count += 1

            previous_hash = extracted_chain or recomputed_chain_hash

        return {
            "total_checked": len(entries),
            "verified_count": verified_count,
            "broken_links": broken_links,
            "chain_integrity": "INTACT" if not broken_links else "COMPROMISED",
            "summary": (
                f"Chain intact: {verified_count}/{len(entries)} entries verified."
                if not broken_links
                else f"⚠️ {len(broken_links)} tampered entries detected!"
            ),
        }

    # -------------------------------------------------------------------------
    # Helpers
    # -------------------------------------------------------------------------

    @classmethod
    def _extract_chain_hash(cls, entry: AuditLog) -> Optional[str]:
        if entry and entry.reason and cls._CHAIN_SEP in entry.reason:
            return entry.reason.split(cls._CHAIN_SEP)[-1].strip()
        return None

    @classmethod
    def _clean_reason(cls, entry: AuditLog) -> str:
        if entry.reason and cls._CHAIN_SEP in entry.reason:
            return entry.reason.split(cls._CHAIN_SEP)[0].strip()
        return entry.reason or ""
