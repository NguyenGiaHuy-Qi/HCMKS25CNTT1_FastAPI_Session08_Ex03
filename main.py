from fastapi import FastAPI, HTTPException, Query, status, Response
from pydantic import BaseModel, Field
from typing import Literal

app = FastAPI()

desks = [
    {
        "id": 1,
        "desk_number": "DSK-A-01",
        "zone": "Zone A - Quiet Space",
        "price_per_day": 150000.0,
        "status": "AVAILABLE"
    },
    {
        "id": 2,
        "desk_number": "DSK-B-02",
        "zone": "Zone B - Creative",
        "price_per_day": 200000.0,
        "status": "AVAILABLE"
    },
    {
        "id": 3,
        "desk_number": "DSK-C-03",
        "zone": "Zone C - Panoramic",
        "price_per_day": 250000.0,
        "status": "MAINTENANCE"
    }
]

bookings = [
    {
        "id": 1,
        "desk_id": 1,
        "customer_name": "Nguyen Van A",
        "booking_date": "2026-07-01",
        "payment_status": "PAID"
    }
]


class Desk(BaseModel):
    desk_number: str
    zone: str
    price_per_day: float = Field(..., gt=0)
    status: Literal["AVAILABLE", "UNAVAILABLE", "MAINTENANCE"]


class Booking(BaseModel):
    desk_id: int
    customer_name: str
    booking_date: str
    payment_status: Literal["PENDING", "PAID", "CANCELLED"]


@app.post("/desks", status_code=status.HTTP_201_CREATED)
def create_desk(desk: Desk):

    for item in desks:
        if item["desk_number"] == desk.desk_number:
            raise HTTPException(
                status_code=400,
                detail="Desk number already exists"
            )

    new_desk = {
        "id": len(desks) + 1,
        "desk_number": desk.desk_number,
        "zone": desk.zone,
        "price_per_day": desk.price_per_day,
        "status": desk.status
    }

    desks.append(new_desk)

    return {
        "message": "Create desk successfully",
        "data": new_desk
    }


@app.get("/desks")
def get_desks(
    zone_keyword: str = Query(None),
    max_price: float = Query(None),
    status: str = Query(None)
):

    result = []

    for desk in desks:

        if zone_keyword:
            if zone_keyword.lower() not in desk["zone"].lower():
                continue

        if max_price is not None:
            if desk["price_per_day"] > max_price:
                continue

        if status:
            if desk["status"] != status:
                continue

        result.append(desk)

    return result


@app.get("/desks/{desk_id}")
def get_desk(desk_id: int):

    for desk in desks:
        if desk["id"] == desk_id:
            return desk

    raise HTTPException(
        status_code=404,
        detail="Desk not found"
    )


@app.put("/desks/{desk_id}")
def update_desk(desk_id: int, desk: Desk):

    desk_found = None

    for item in desks:
        if item["id"] == desk_id:
            desk_found = item
            break

    if desk_found is None:
        raise HTTPException(
            status_code=404,
            detail="Desk not found"
        )

    for item in desks:
        if item["desk_number"] == desk.desk_number and item["id"] != desk_id:
            raise HTTPException(
                status_code=400,
                detail="Desk number already exists"
            )

    desk_found["desk_number"] = desk.desk_number
    desk_found["zone"] = desk.zone
    desk_found["price_per_day"] = desk.price_per_day
    desk_found["status"] = desk.status

    return {
        "message": "Update desk successfully",
        "data": desk_found
    }


@app.delete("/desks/{desk_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_desk(desk_id: int):

    for desk in desks:
        if desk["id"] == desk_id:
            desks.remove(desk)
            return Response(status_code=status.HTTP_204_NO_CONTENT)

    raise HTTPException(
        status_code=404,
        detail="Desk not found"
    )
@app.post("/bookings", status_code=status.HTTP_201_CREATED)
def create_booking(booking: Booking):

    desk = None

    for item in desks:
        if item["id"] == booking.desk_id:
            desk = item
            break

    if desk is None:
        raise HTTPException(
            status_code=404,
            detail="Desk not found"
        )

    if desk["status"] != "AVAILABLE":
        raise HTTPException(
            status_code=400,
            detail="Desk is not available"
        )

    for item in bookings:
        if (
            item["desk_id"] == booking.desk_id
            and item["booking_date"] == booking.booking_date
        ):
            raise HTTPException(
                status_code=400,
                detail="This desk has already been booked on this date"
            )

    if bookings:
        new_id = max(item["id"] for item in bookings) + 1
    else:
        new_id = 1

    new_booking = {
        "id": new_id,
        "desk_id": booking.desk_id,
        "customer_name": booking.customer_name,
        "booking_date": booking.booking_date,
        "payment_status": booking.payment_status
    }

    bookings.append(new_booking)

    return {
        "message": "Create booking successfully",
        "data": new_booking
    }


@app.get("/bookings")
def get_bookings():
    return bookings


@app.get("/bookings/{booking_id}")
def get_booking(booking_id: int):

    for booking in bookings:
        if booking["id"] == booking_id:
            return booking

    raise HTTPException(
        status_code=404,
        detail="Booking not found"
    )


@app.put("/bookings/{booking_id}")
def update_booking(booking_id: int, booking: Booking):

    booking_found = None

    for item in bookings:
        if item["id"] == booking_id:
            booking_found = item
            break

    if booking_found is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    desk = None

    for item in desks:
        if item["id"] == booking.desk_id:
            desk = item
            break

    if desk is None:
        raise HTTPException(
            status_code=404,
            detail="Desk not found"
        )

    if desk["status"] != "AVAILABLE":
        raise HTTPException(
            status_code=400,
            detail="Desk is not available"
        )

    for item in bookings:
        if (
            item["desk_id"] == booking.desk_id
            and item["booking_date"] == booking.booking_date
            and item["id"] != booking_id
        ):
            raise HTTPException(
                status_code=400,
                detail="This desk has already been booked on this date"
            )

    booking_found["desk_id"] = booking.desk_id
    booking_found["customer_name"] = booking.customer_name
    booking_found["booking_date"] = booking.booking_date
    booking_found["payment_status"] = booking.payment_status

    return {
        "message": "Update booking successfully",
        "data": booking_found
    }


@app.delete("/bookings/{booking_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_booking(booking_id: int):

    for booking in bookings:
        if booking["id"] == booking_id:
            bookings.remove(booking)
            return Response(status_code=status.HTTP_204_NO_CONTENT)

    raise HTTPException(
        status_code=404,
        detail="Booking not found"
    )