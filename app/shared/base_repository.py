from typing import Generic, TypeVar
from sqlalchemy import select, func, or_
from app.shared.pagination import SearchParams
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.core.database import Base


ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):

    def __init__(self, db: Session, model: type[ModelType]):
        self.db = db
        self.model = model

    def create(self, entity: ModelType) -> ModelType:
        self.db.add(entity)
        self.db.flush()
        self.db.refresh(entity)

        return entity

    def get_by_id(self, entity_id: int) -> ModelType | None:
        return self.db.get(self.model, entity_id)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[ModelType]:

        stmt = (
            select(self.model)
            .order_by(self.model.id)
            .offset(skip)
            .limit(limit)
        )

        return list(self.db.scalars(stmt).all())

    def update(self, entity: ModelType) -> ModelType:
        self.db.flush()
        self.db.refresh(entity)

        return entity

    def delete(self, entity: ModelType) -> None:
        self.db.delete(entity)
        self.db.flush()

    def count(self) -> int:
        stmt = select(func.count()).select_from(self.model)

        return self.db.scalar(stmt) or 0

    def exists(self, entity_id: int) -> bool:
        return self.get_by_id(entity_id) is not None
        search_fields: tuple[str, ...] = ()

    filter_fields: tuple[str, ...] = ()

    sortable_fields: tuple[str, ...] = ("id",)

    def apply_filters(self, stmt, params):

        for field in self.filter_fields:

            value = getattr(params, field, None)

            if value is not None:

                column = getattr(self.model, field)

                stmt = stmt.where(column == value)

        return stmt

    def get_paginated(
        self,
        params: SearchParams
    ) -> tuple[list[ModelType], int]:

        stmt = select(self.model)

        # Search
        if params.search and self.search_fields:

            conditions = [
                getattr(self.model, field).icontains(
                    params.search,
                    autoescape=True
                )
                for field in self.search_fields
            ]

            stmt = stmt.where(or_(*conditions))

        # Filters
        stmt = self.apply_filters(stmt, params)

        # Count matching records before pagination
        count_stmt = select(func.count()).select_from(
            stmt.subquery()
        )

        total = self.db.scalar(count_stmt) or 0

        # Sorting
        sort_by = params.sort_by

        if sort_by not in self.sortable_fields:
            raise ValueError("Invalid sorting field")

        sort_column = getattr(self.model, sort_by)

        if params.sort_order == "desc":

            stmt = stmt.order_by(
                sort_column.desc(),
                self.model.id.desc()
            )

        else:

            stmt = stmt.order_by(
                sort_column.asc(),
                self.model.id.asc()
            )

        # Pagination
        stmt = stmt.offset(params.offset).limit(
            params.page_size
        )

        items = list(self.db.scalars(stmt).all())

        return items, total