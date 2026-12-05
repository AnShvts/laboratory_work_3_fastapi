from datetime import datetime

from .config import Settings
from .repository import TicketRepository
from .exceptions import InvalidStatusTransitionError
from .schemas import (
    Ticket,
    TicketCreate,
    TicketUpdate,
    TicketPage,
    TicketStatus,
    Priority,
    ALLOWED_TRANSITIONS,
)


class TicketService:
    def __init__(
        self,
        repository: TicketRepository,
        settings: Settings
    ) -> None:
        self._repository = repository
        self._settings = settings

    def create_ticket(self, payload: TicketCreate) -> Ticket:
        ticket = Ticket(
            id=self._repository.next_id(),
            title=payload.title,
            description=payload.description,
            priority=payload.priority,
            assignee=payload.assignee,
            status=TicketStatus.open,
            created_at=datetime.now(),
        )
        return self._repository.add(ticket)

    def get_ticket(self, ticket_id: int) -> Ticket:
        return self._repository.get(ticket_id)

    def list_tickets(
        self,
        sort_by: str,
        order: str,
        page: int,
        page_size: int | None,
    ) -> TicketPage:

        if page_size is None:
            page_size = self._settings.default_page_size

        page_size = min(
            page_size,
            self._settings.max_page_size
        )

        tickets = self._repository.list_all()

        if sort_by == "priority":
            priority_order = {
                Priority.low: 1,
                Priority.normal: 2,
                Priority.high: 3,
                Priority.urgent: 4,
            }
            tickets.sort(
                key=lambda ticket: priority_order[ticket.priority],
                reverse=(order == "desc")
            )
        else:
            tickets.sort(
                key=lambda ticket: ticket.created_at,
                reverse=(order == "desc")
            )

        start = (page - 1) * page_size
        end = start + page_size

        return TicketPage(
            items=tickets[start:end],
            total=len(tickets),
            page=page,
            page_size=page_size,
        )

    def update_ticket(
        self,
        ticket_id: int,
        changes: TicketUpdate
    ) -> Ticket:

        ticket = self._repository.get(ticket_id)

        update_data = changes.model_dump(exclude_unset=True)

        for field in ("priority", "status"):
            if field in update_data and update_data[field] is None:
                del update_data[field]

        new_status = update_data.get("status")

        if new_status is not None and new_status != ticket.status:
            if new_status not in ALLOWED_TRANSITIONS[ticket.status]:
                raise InvalidStatusTransitionError(
                    ticket.status,
                    new_status
                )

        updated_ticket = ticket.model_copy(update=update_data)

        return self._repository.update(updated_ticket)

    def delete_ticket(self, ticket_id: int) -> None:
        self._repository.delete(ticket_id)