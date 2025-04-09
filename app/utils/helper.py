from typing import Type
from pydantic import BaseModel
from datetime import datetime, timedelta

def map_to_pydantic(sqlalchemy_obj, pydantic_model: Type[BaseModel]):
    data = {key: getattr(sqlalchemy_obj,key, None) for key in pydantic_model.__annotations__.keys()}
    return pydantic_model(**data)

def get_previous_wednesday(date: datetime):
    #Wednesday represented by 2
    if date.weekday() == 2:
        return date.date() #datetime.combine(date.date(), datetime.min.time())
    else:
        return (date - timedelta(days=(date.weekday() - 2)%7 or 7)).date()#datetime.combine((date - timedelta(days=(date.weekday() - 2)%7 or 7)).date(),datetime.min.time())

def get_future_tuesday(date: datetime):
    if date.weekday() == 1:
        return date.date()
    else:
        return (date + timedelta(days=(8 - date.weekday()) % 7 or 7)).date()
#print(get_previous_wednesday(datetime.today()))
#print(get_future_tuesday(datetime.today()))