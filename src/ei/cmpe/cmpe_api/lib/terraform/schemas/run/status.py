"""
Module for the status of the Terraform runs Pydantic schemas
"""

from enum import Enum


class RunStatus(Enum):
    """
    Status of a Run

    Documentation : https://developer.hashicorp.com/terraform/enterprise/api-docs/run#runs-api
    """

    APPLIED = "applied"
    APPLY_QUEUED = "apply_queued"
    APPLYING = "applying"
    CANCELED = "canceled"
    CONFIRMED = "confirmed"
    COST_ESTIMATED = "cost_estimated"
    COST_ESTIMATING = "cost_estimating"
    DISCARDED = "discarded"
    ERRORED = "errored"
    FETCHING = "fetching"
    FETCHING_COMPLETED = "fetching_completed"
    FORCE_CANCELED = "force_canceled"
    PENDING = "pending"
    PLAN_QUEUED = "plan_queued"
    PLANNED = "planned"
    PLANNED_AND_FINISHED = "planned_and_finished"
    PLANNED_AND_SAVED = "planned_and_saved"
    PLANNING = "planning"
    POLICY_CHECKED = "policy_checked"
    POLICY_CHECKING = "policy_checking"
    POLICY_OVERRIDE = "policy_override"
    POLICY_SOFT_FAILED = "policy_soft_failed"
    POST_PLAN_COMPLETED = "post_plan_completed"
    POST_PLAN_RUNNING = "post_plan_running"
    PRE_PLAN_COMPLETED = "pre_plan_completed"
    PRE_PLAN_RUNNING = "pre_plan_running"
    QUEUING = "queuing"
