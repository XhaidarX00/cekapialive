from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from typing import Annotated
from uuid import UUID

from app.domains.monitors.services import monitor_service
from app.domains.monitors.schemas import MonitorCreate

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Render the main dashboard."""
    monitors = await monitor_service.get_monitors()
    return templates.TemplateResponse("monitors/list.html", {
        "request": request, 
        "monitors": monitors,
        "is_partial": False
    })

@router.get("/monitors/list", response_class=HTMLResponse)
async def list_monitors(request: Request):
    """Return just the table rows for HTMX polling."""
    monitors = await monitor_service.get_monitors()
    return templates.TemplateResponse("monitors/list.html", {
        "request": request, 
        "monitors": monitors,
        "is_partial": True
    })

@router.post("/monitors", response_class=HTMLResponse)
async def create_monitor(
    request: Request,
    name: Annotated[str, Form()],
    url: Annotated[str, Form()],
    interval: Annotated[int, Form()] = 60
):
    """Create a monitor and return the updated list."""
    monitor_data = MonitorCreate(name=name, url=url, interval=interval) # type: ignore
    await monitor_service.create_monitor(monitor_data)
    
    # Return updated list
    monitors = await monitor_service.get_monitors()
    return templates.TemplateResponse("monitors/list.html", {
        "request": request,    
        "monitors": monitors,
        "is_partial": True
    })

@router.delete("/monitors/{monitor_id}", response_class=HTMLResponse)
async def delete_monitor(
    request: Request,
    monitor_id: UUID
):
    await monitor_service.delete_monitor(monitor_id)
    
    monitors = await monitor_service.get_monitors()
    return templates.TemplateResponse("monitors/list.html", {
        "request": request, 
        "monitors": monitors,
        "is_partial": True
    })
