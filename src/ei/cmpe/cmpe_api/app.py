"""
Main module of the application
"""

import os

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from ei.cmpe.cmpe_api.config.settings.environment import Environment
from ei.cmpe.cmpe_api.endpoints import router
from ei.cmpe.cmpe_api.middleware import catch_exception, handle_validation_error

tags_metadata = [
    {"name": "Admin", "description": "Admin operations"},
    {"name": "Authentication", "description": "Authentication operations"},
    {"name": "Projects", "description": "Project management operations"},
    {"name": "Services", "description": "Service operations"},
    {"name": "Status", "description": "Health check operations"},
    {"name": "Referentials", "description": "Reference data operations"},
]

app = FastAPI(
    title="cmpe",
    description="Cloud Management Platform",
    version=os.getenv("EI_CICD_IMAGE_TAG", "0.0.0-local"),
    root_path="/api",
    openapi_tags=tags_metadata,
)

# origins for which we allow CORS (Cross-Origin Resource Sharing)
# you could add http://your_vm_hostname:8000
# origins = [
#    "http://localhost:8000",  # locally served docs
#    "https://pages-si.cloud.cm-cic.fr/cmaf/ei",  # deployed docs
# ]
#
# app.add_middleware(CORSMiddleware, allow_origins=origins)

app.middleware("http")(catch_exception)

app.exception_handler(RequestValidationError)(handle_validation_error)

app.include_router(router)

if os.getenv("ENVIRONMENT") == Environment.LOCAL.value:
    print("test")
    from ei.cmpe.cmpe_api.dependencies.dev import setup_dev_overrides

    setup_dev_overrides(app)
