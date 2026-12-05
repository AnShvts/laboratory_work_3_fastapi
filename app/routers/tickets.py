from fastapi import APIRouter, Depends, Query, status

from ..dependencies import get_service
from ..service import TicketService
from ..schemas import Ticket, TicketCreate, TicketUpdate, TicketPage


router = APIRouter(
    prefix="/tickets",
    tags=["tickets"]
)


@router.post(
    "",
    response_model=Ticket,
    status_code=status.HTTP_201_CREATED,
    summary="Создать тикет",
)
def create_ticket(
    payload: TicketCreate,
    service: TicketService = Depends(get_service),
):
    return service.create_ticket(payload)


@router.get(
    "",
    response_model=TicketPage,
    summary="Получить список тикетов",
)
def list_tickets(
    sort_by: str = Query("created_at", pattern="^(created_at|priority)$"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    page: int = Query(1, ge=1),
    page_size: int | None = Query(None, ge=1),
    service: TicketService = Depends(get_service),
):
    return service.list_tickets(
        sort_by,
        order,
        page,
        page_size
    )


@router.get(
    "/{ticket_id}",
    response_model=Ticket,
    summary="Получить тикет по id",
)
def get_ticket(
    ticket_id: int,
    service: TicketService = Depends(get_service),
):
    return service.get_ticket(ticket_id)


@router.patch(
    "/{ticket_id}",
    response_model=Ticket,
    summary="Изменить часть данных тикета",
)
def update_ticket(
    ticket_id: int,
    changes: TicketUpdate,
    service: TicketService = Depends(get_service),
):
    return service.update_ticket(ticket_id, changes)


@router.delete(
    "/{ticket_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить тикет",
)
def delete_ticket(
    ticket_id: int,
    service: TicketService = Depends(get_service),
):
    service.delete_ticket(ticket_id)