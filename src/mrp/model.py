"""Planning model. Time is in weekly buckets numbered 0..horizon-1; quantities are integers."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Item(BaseModel):
    model_config = ConfigDict(frozen=True)
    code: str
    lead_time: int = Field(ge=0)  # weeks between order release and receipt
    on_hand: int = Field(default=0, ge=0)
    safety_stock: int = Field(default=0, ge=0)
    lot_min: int = Field(default=1, ge=1)  # planned (not yet applied)
    make: bool = False  # True = manufactured from its BOM, False = purchased


class BomLine(BaseModel):
    model_config = ConfigDict(frozen=True)
    parent: str
    child: str
    qty_per: int = Field(gt=0)


class Demand(BaseModel):
    model_config = ConfigDict(frozen=True)
    id: str
    item: str
    week: int = Field(ge=0)
    qty: int = Field(gt=0)


class Problem(BaseModel):
    model_config = ConfigDict(frozen=True)
    horizon: int = Field(gt=0)
    items: tuple[Item, ...]
    bom: tuple[BomLine, ...] = ()
    demand: tuple[Demand, ...] = ()

    @model_validator(mode="after")
    def _references(self) -> "Problem":
        codes = [i.code for i in self.items]
        if len(set(codes)) != len(codes):
            raise ValueError("item codes must be unique")
        known = set(codes)
        for b in self.bom:
            if b.parent not in known or b.child not in known:
                raise ValueError(f"BOM line {b.parent}->{b.child} refers to an unknown item")
            if b.parent == b.child:
                raise ValueError(f"item {b.parent} cannot contain itself")
        for d in self.demand:
            if d.item not in known:
                raise ValueError(f"demand {d.id} refers to unknown item {d.item}")
            if d.week >= self.horizon:
                raise ValueError(f"demand {d.id} is beyond the horizon")
        return self

    def item(self, code: str) -> Item:
        for i in self.items:
            if i.code == code:
                return i
        raise KeyError(code)
