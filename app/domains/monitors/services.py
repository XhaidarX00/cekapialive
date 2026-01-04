from datetime import datetime
from uuid import UUID
import httpx
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from app.db.query_helper import query_helper
from app.domains.monitors.schemas import MonitorCreate, MonitorUpdate, MonitorResponse
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MonitorService:
    def __init__(self, scheduler: AsyncIOScheduler):
        self.scheduler = scheduler

    async def start_scheduler(self):
        """Load all active monitors and schedule them on startup."""
        monitors = await query_helper.fetch_all("SELECT * FROM monitors WHERE is_active = TRUE")
        
        for monitor in monitors:
            # Monitors dicts from asyncpg are accessible by key
            self._schedule_job(monitor['id'], monitor['url'], monitor['interval'], monitor['name'])
        
        self.scheduler.start()

    def _schedule_job(self, monitor_id: UUID, url: str, interval: int, name: str):
        """Helper to add/update a job in the scheduler."""
        job_id = str(monitor_id)
        if self.scheduler.get_job(job_id):
            self.scheduler.remove_job(job_id)
        
        self.scheduler.add_job(
            self.ping_url,
            trigger=IntervalTrigger(seconds=interval),
            id=job_id,
            args=[monitor_id, url],
            replace_existing=True
        )
        logger.info(f"Scheduled monitor: {name} ({url}) every {interval}s")

    def _remove_job(self, monitor_id: UUID):
        """Helper to remove a job from the scheduler."""
        job_id = str(monitor_id)
        if self.scheduler.get_job(job_id):
            self.scheduler.remove_job(job_id)
            logger.info(f"Removed job for monitor: {monitor_id}")

    @staticmethod
    async def ping_url(monitor_id: UUID, url: str):
        """Background job to ping the URL and update DB."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url)
                status_code = response.status_code
        except httpx.RequestError:
            status_code = 0 # Indicates failure/timeout
        except Exception as e:
            logger.error(f"Error pinging {url}: {e}")
            status_code = 0

        await query_helper.execute_query(
            "UPDATE monitors SET last_status = $1, last_checked = $2 WHERE id = $3",
            status_code, datetime.now(), monitor_id
        )
        logger.info(f"Pinged {url}: Status {status_code}")

    async def get_monitors(self):
        monitors = await query_helper.fetch_all("SELECT * FROM monitors ORDER BY created_at DESC")
        return [MonitorResponse(**m) for m in monitors]

    async def create_monitor(self, monitor_data: MonitorCreate) -> MonitorResponse:
        query = """
            INSERT INTO monitors (name, url, interval, is_active)
            VALUES ($1, $2, $3, $4)
            RETURNING *
        """
        row = await query_helper.fetch_one(
            query, 
            monitor_data.name, 
            str(monitor_data.url), 
            monitor_data.interval, 
            monitor_data.is_active
        )
        
        if row['is_active']: # type: ignore
            self._schedule_job(row['id'], row['url'], row['interval'], row['name']) # type: ignore
            
        return MonitorResponse(**row) # type: ignore

    async def delete_monitor(self, monitor_id: UUID):
        await query_helper.execute_query("DELETE FROM monitors WHERE id = $1", monitor_id)
        self._remove_job(monitor_id)

    async def toggle_monitor(self, monitor_id: UUID):
         # Fetch to get current state
        monitor = await query_helper.fetch_one("SELECT * FROM monitors WHERE id = $1", monitor_id)
        if not monitor:
            return None

        # Toggle
        new_status = not monitor['is_active']
        
        updated_monitor = await query_helper.fetch_one(
            "UPDATE monitors SET is_active = $1 WHERE id = $2 RETURNING *",
            new_status, monitor_id
        )

        if updated_monitor['is_active']: # type: ignore
            self._schedule_job(updated_monitor['id'], updated_monitor['url'], updated_monitor['interval'], updated_monitor['name']) # type: ignore
        else:
            self._remove_job(updated_monitor['id']) # type: ignore
            
        return MonitorResponse(**updated_monitor) # type: ignore

# Global scheduler instance to be initialized in main.py
scheduler = AsyncIOScheduler()
monitor_service = MonitorService(scheduler)
