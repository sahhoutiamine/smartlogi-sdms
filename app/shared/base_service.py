from contextlib import contextmanager
from app.shared.pagination import paginate
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


from app.core.exceptions import (
    NotFoundException,
    ConflictException
)


class BaseService:

    def __init__(self, db: Session, repository, mapper, entity_name):
        self.db = db
        self.repository = repository
        self.mapper = mapper
        self.entity_name = entity_name

    @contextmanager
    def transaction(self):

        try:
            yield
            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()

            raise ConflictException(
                "Operation conflicts with existing database records"
            ) from exc

        except Exception:
            self.db.rollback()
            raise

    def get_entity(self, entity_id: int):

        entity = self.repository.get_by_id(entity_id)

        if entity is None:
            raise NotFoundException(
                f"{self.entity_name} {entity_id} not found"
            )

        return entity

    def get_for_write(self, entity_id: int):
        return self.get_entity(entity_id)

    def validate_create(self, data):
        pass

    def validate_update(self, entity, data):
        pass

    def create(self, data):

        with self.transaction():

            self.validate_create(data)

            entity = self.mapper.to_model(data)
            entity = self.repository.create(entity)

            response = self.mapper.to_response(entity)

        return response

    def get_by_id(self, entity_id: int):

        entity = self.get_entity(entity_id)

        return self.mapper.to_response(entity)

    def get_all(self, skip: int = 0, limit: int = 100):

        entities = self.repository.get_all(skip, limit)

        return [
            self.mapper.to_response(entity)
            for entity in entities
        ]

    def update(self, entity_id: int, data):

        with self.transaction():

            entity = self.get_for_write(entity_id)

            self.validate_update(entity, data)

            entity = self.mapper.update_model(entity, data)
            entity = self.repository.update(entity)

            response = self.mapper.to_response(entity)

        return response

    def delete(self, entity_id: int):

        with self.transaction():

            entity = self.get_for_write(entity_id)
            self.repository.delete(entity)
    
    def get_paginated(self, params):

        entities, total = self.repository.get_paginated(
            params
        )

        items = [
            self.mapper.to_response(entity)
            for entity in entities
        ]

        return paginate(items, total, params)