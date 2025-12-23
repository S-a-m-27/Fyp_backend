from fastapi import APIRouter,Depends,HTTPException,status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.database.connections import get_db
from app.auth.schemas import UserCreate,SignupResponse,Authresponse,UserLogin,PatientSignup,PatientLogin,PatientResponse,PatientAuthResponse
import logging
from app.auth.utils import check_user_exsists,create_user,authenticate_user,check_patient_exsists,create_patient,authenticate_patient
from app.auth.jwt_handler import create_Acess_token
logger = logging.getLogger(__name__)

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

@router.post("/signup",response_model=SignupResponse,status_code=status.HTTP_201_CREATED)
async def user_signup(user_data: UserCreate, db: Session=Depends(get_db)):
    try:
        logger.info(f"Signup attempt for email {user_data.email} , name: {user_data.fname} {user_data.lname}")
        if check_user_exsists(db,user_data.email):
            logger.info(f"Email already registered - {user_data.email}")
            raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered"
            )
        if len(user_data.password) < 8:
            logger.info(f"Password Length is too short for email {user_data.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password Length too short must be 8 characters long"
            )

        user = create_user(db, user_data.email ,user_data.password , user_data.fname , user_data.lname ,user_data.age)
        logger.info(f"Signup successful for email: {user_data.email}")
        return SignupResponse(
            message="User created successfully",
            email=user_data.email
        )
    except Exception as e:
        logger.error(f"Unexpected error during signup: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during signup"
        )

@router.post("/login",response_model=Authresponse)
async def login_user(data : UserLogin,db : Session = Depends(get_db)):

    try:
        logger.info(f"Atempt for email {data.email} ")
        user = authenticate_user(db,data.email,data.password)

        if not user:
            logger.warning(f"Login failed: Invalid credentials for email: {data.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        access_token = create_Acess_token(data={"sub": user.email})
        logger.info(f"Login successful for email: {user.email}")
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": user
        }
    except Exception as e:
        logger.error(f"Unexpected error during login: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during login"
        )

@router.post("/patient-signup",status_code=status.HTTP_201_CREATED )
async def patient_signup( data : PatientSignup, db : Session = Depends(get_db)):

    try:

        logger.info(f"Patient signup endpoint called with info Patient name : {data.name} , Caretaker Email : {data.email}")
        if check_patient_exsists(db , data.email ,data.name):
            logger.info(f"Patient already exsists with this name and email ")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Patient already exsists with this name under this caretaker email"
            )

        patient = create_patient( db , data.name , data.email , data.pin , data.age , data.interest)
        if patient:
            logger.info("Patient Created Succesfully")
    except Exception as e:
        logger.error(f"Unexpected error during patient signup: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during patient signup"
        )

@router.post("/patient-login",response_model=PatientAuthResponse)
async def patient_login(data : PatientLogin,db : Session = Depends(get_db)):

    try:
        logger.info(f"Atempt for patient_id {data.patient_id}")
        patient = authenticate_patient(db,data.patient_id,data.pin)

        if not patient:
            logger.warning(f"Login failed: Invalid credentials for patient_id: {data.patient_id}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect patient ID or pin",
                headers={"WWW-Authenticate": "Bearer"},
            )
        access_token = create_Acess_token(data={"sub": str(patient.id)})
        logger.info(f"Login successful for patient: {patient.patient_name} (id: {patient.id})")
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "patient": patient
        }
    except Exception as e:
        logger.error(f"Unexpected error during patient login: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during patient login"
        )














