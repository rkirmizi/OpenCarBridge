"""Persistent, per-user vehicle threshold policies."""
from datetime import datetime, timezone

from sqlalchemy import Engine, select, text
from sqlmodel import Session

from opencarbridge.alerts import AlertEvent, ThresholdPolicy, evaluate_threshold
from opencarbridge.models import ThresholdPolicyRecord


def list_thresholds(
    engine: Engine, user_id: str, vehicle_id: str
) -> tuple[ThresholdPolicyRecord, ...]:
    with Session(engine) as session:
        rows: tuple[ThresholdPolicyRecord, ...] = tuple(session.execute(
            select(ThresholdPolicyRecord)
            .where(text(
                "user_id = :user_id AND vehicle_id = :vehicle_id"
            ).bindparams(user_id=user_id, vehicle_id=vehicle_id))
            .order_by(ThresholdPolicyRecord.metric, ThresholdPolicyRecord.code)
        ).scalars().all())
    return rows


def put_threshold(
    engine: Engine,
    user_id: str,
    vehicle_id: str,
    metric: str,
    policy: ThresholdPolicy,
    *,
    active: bool = False,
) -> ThresholdPolicyRecord:
    with Session(engine) as session:
        with session.begin():
            row = session.execute(
                select(ThresholdPolicyRecord).where(text(
                    "user_id = :user_id AND vehicle_id = :vehicle_id "
                    "AND metric = :metric AND code = :code"
                ).bindparams(
                    user_id=user_id,
                    vehicle_id=vehicle_id,
                    metric=metric,
                    code=policy.code,
                ))
            ).scalars().first()
            if row is None:
                row = ThresholdPolicyRecord(
                    user_id=user_id,
                    vehicle_id=vehicle_id,
                    metric=metric,
                    code=policy.code,
                    lower=policy.lower,
                    upper=policy.upper,
                    hysteresis=policy.hysteresis,
                    active=active,
                    updated_at=datetime.now(timezone.utc),
                )
                session.add(row)
            else:
                row.lower = policy.lower
                row.upper = policy.upper
                row.hysteresis = policy.hysteresis
                row.active = active
                row.updated_at = datetime.now(timezone.utc)
            session.flush()
            session.expunge(row)
            return row


def evaluate_threshold_record(
    engine: Engine,
    user_id: str,
    vehicle_id: str,
    metric: str,
    code: str,
    value: float | None,
    observed_at: datetime,
) -> tuple[bool, bool, AlertEvent | None]:
    with Session(engine) as session:
        with session.begin():
            row = session.execute(
                select(ThresholdPolicyRecord).where(text(
                    "user_id = :user_id AND vehicle_id = :vehicle_id "
                    "AND metric = :metric AND code = :code"
                ).bindparams(
                    user_id=user_id,
                    vehicle_id=vehicle_id,
                    metric=metric,
                    code=code,
                ))
            ).scalars().first()
            if row is None:
                return False, False, None
            policy = ThresholdPolicy(
                code=row.code,
                lower=row.lower,
                upper=row.upper,
                hysteresis=row.hysteresis,
            )
            event = evaluate_threshold(value, policy, row.active, observed_at)
            was_active = row.active
            if event is not None:
                row.active = event.active
                row.updated_at = datetime.now(timezone.utc)
            return row.active, was_active != row.active, event
