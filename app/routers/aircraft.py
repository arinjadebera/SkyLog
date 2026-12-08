from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import Aircraft, Flight
from app.schemas.aircraft import AircraftCreate
from app.auth.dependencies import get_current_user
from fastapi import HTTPException

router = APIRouter(prefix="/api/aircraft", tags=["Aircraft"])


from fastapi import status


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_aircraft(
    request: AircraftCreate,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user),
):
    duplicate = (
        db.query(Aircraft)
        .filter(
            Aircraft.owner_id == current_user,
            Aircraft.registration == request.registration.strip().upper(),
        )
        .first()
    )
    if duplicate:
        raise HTTPException(status_code=409, detail="Aircraft registration already exists.")

    aircraft = Aircraft(
        registration=request.registration.strip().upper(),
        manufacturer=request.manufacturer.strip(),
        model=request.model.strip(),
        aircraft_type=request.aircraft_type,
        engine_type=request.engine_type,
        owner_id=current_user,
    )

    db.add(aircraft)
    db.commit()
    db.refresh(aircraft)

    return aircraft


@router.get("/")
def get_aircraft(
    db: Session = Depends(get_db), current_user: int = Depends(get_current_user)
):

    aircraft = db.query(Aircraft).filter(Aircraft.owner_id == current_user).all()

    return aircraft


@router.get("/{aircraft_id}")
def get_aircraft_by_id(
    aircraft_id: int,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user),
):

    aircraft = (
        db.query(Aircraft)
        .filter(Aircraft.aircraft_id == aircraft_id, Aircraft.owner_id == current_user)
        .first()
    )

    if aircraft is None:
        raise HTTPException(status_code=404, detail="Aircraft not found.")

    return aircraft


@router.put("/{aircraft_id}")
def update_aircraft(
    aircraft_id: int,
    request: AircraftCreate,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user),
):

    aircraft = (
        db.query(Aircraft)
        .filter(Aircraft.aircraft_id == aircraft_id, Aircraft.owner_id == current_user)
        .first()
    )

    if aircraft is None:
        raise HTTPException(status_code=404, detail="Aircraft not found.")

    duplicate = (
        db.query(Aircraft)
        .filter(
            Aircraft.owner_id == current_user,
            Aircraft.registration == request.registration.strip().upper(),
            Aircraft.aircraft_id != aircraft_id,
        )
        .first()
    )
    if duplicate:
        raise HTTPException(status_code=409, detail="Aircraft registration already exists.")

    aircraft.registration = request.registration.strip().upper()
    aircraft.manufacturer = request.manufacturer.strip()
    aircraft.model = request.model.strip()
    aircraft.aircraft_type = request.aircraft_type
    aircraft.engine_type = request.engine_type

    db.commit()
    db.refresh(aircraft)

    return aircraft


@router.delete("/{aircraft_id}")
def delete_aircraft(
    aircraft_id: int,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user),
):

    aircraft = (
        db.query(Aircraft)
        .filter(Aircraft.aircraft_id == aircraft_id, Aircraft.owner_id == current_user)
        .first()
    )

    if aircraft is None:
        raise HTTPException(status_code=404, detail="Aircraft not found.")

    linked_flight = (
        db.query(Flight)
        .filter(Flight.owner_id == current_user, Flight.aircraft_id == aircraft_id)
        .first()
    )
    if linked_flight:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete an aircraft that has logged flights.",
        )

    db.delete(aircraft)
    db.commit()

    return {"message": "Aircraft deleted successfully."}
