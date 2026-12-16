import re
from decimal import Decimal
from typing import Annotated, ClassVar

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator
)


def validate_phone(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("Phone number must be a string")

    value = re.sub(r"[\s\-()]", "", value)

    if re.fullmatch(r"0[567]\d{8}", value):
        value = "+212" + value[1:]

    if not re.fullmatch(r"\+212[567]\d{8}", value):
        raise ValueError("Invalid Moroccan phone number")

    return value


PhoneNumber = Annotated[str, BeforeValidator(validate_phone)]

Name = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=2,
        max_length=100
    )
]

Address = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=5,
        max_length=255
    )
]

PositiveId = Annotated[int, Field(gt=0)]

Weight = Annotated[
    Decimal,
    Field(gt=0, max_digits=10, decimal_places=2)
]

Price = Annotated[
    Decimal,
    Field(ge=0, max_digits=10, decimal_places=2)
]

Description = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=2000
    )
]


class AppSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ResponseSchema(AppSchema):
    model_config = ConfigDict(from_attributes=True)


class UpdateSchema(AppSchema):
    nullable_fields: ClassVar[set[str]] = set()

    @model_validator(mode="after")
    def validate_null_fields(self):
        for field in self.model_fields_set:
            if (
                getattr(self, field) is None
                and field not in self.nullable_fields
            ):
                raise ValueError(f"{field} cannot be null")

        return self