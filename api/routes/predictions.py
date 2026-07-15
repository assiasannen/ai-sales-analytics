"""Prediction placeholder routes for future ML outputs."""

from __future__ import annotations

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/predictions", tags=["predictions"])
