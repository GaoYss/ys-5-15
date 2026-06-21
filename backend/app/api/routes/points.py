from fastapi import APIRouter

from app.schemas.loyalty import (
    EarnPointsRequest,
    OperationResult,
    PointRule,
    PointRuleUpdate,
    Transaction,
    TrialCalcRequest,
    TrialCalcResult,
)
from app.services.loyalty_service import LoyaltyService

router = APIRouter()
service = LoyaltyService()


@router.get("/rules", response_model=list[PointRule])
def list_rules() -> list[dict]:
    return service.list_point_rules()


@router.put("/rules/{rule_id}", response_model=PointRule)
def update_rule(rule_id: int, payload: PointRuleUpdate) -> dict:
    return service.update_point_rule(
        rule_id, payload.name, payload.description, payload.amount_per_point, payload.multiplier, payload.active
    )


@router.post("/rules/trial-calc", response_model=TrialCalcResult)
def trial_calc(payload: TrialCalcRequest) -> dict:
    return service.trial_calc(payload.amount, payload.amount_per_point, payload.multiplier)


@router.post("/earn", response_model=OperationResult)
def earn_points(payload: EarnPointsRequest) -> dict:
    return service.earn_points(payload.member_id, payload.amount, payload.rule_id)


@router.get("/transactions", response_model=list[Transaction])
def list_transactions() -> list[dict]:
    return service.list_transactions()
