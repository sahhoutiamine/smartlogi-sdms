from math import ceil
from typing import Generic, TypeVar, Literal

from pydantic import Field, StringConstraints
from typing import Annotated

from app.shared.validators import AppSchema


T = TypeVar("T")


class PaginationParams(AppSchema):

    page: int = Field(default=1, ge=1)

    page_size: int = Field(default=10, ge=1, le=100)

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


class SearchParams(PaginationParams):

    search: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=100
        )
    ] | None = None

    sort_order: Literal["asc", "desc"] = "desc"


class PaginatedResponse(AppSchema, Generic[T]):

    items: list[T]

    total: int

    page: int

    page_size: int

    total_pages: int

    has_next: bool

    has_previous: bool


def paginate(
    items: list[T],
    total: int,
    params: PaginationParams
) -> PaginatedResponse[T]:

    total_pages = ceil(total / params.page_size)

    return PaginatedResponse(
        items=items,
        total=total,
        page=params.page,
        page_size=params.page_size,
        total_pages=total_pages,
        has_next=params.page < total_pages,
        has_previous=params.page > 1 and total_pages > 0
    )