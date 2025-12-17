from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import pyotp, qrcode, io, base64

router = APIRouter(prefix="/auth", tags=["Auth"])

# =========================
# SCHEMAS (DATA CONTRACT)
# =========================
class MfaSetupRequest(BaseModel):
    email: str
    mfa_secret: str

class VerifyOtpRequest(BaseModel):
    email: str
    mfa_secret: str
    otp: str


# =========================
# POST /auth/mfa/setup
# (Generate QR Code)
# =========================
@router.post("/mfa/setup")
async def setup_mfa(data: MfaSetupRequest):
    """
    Called by Node backend when user enables MFA
    """

    if not data.mfa_secret:
        raise HTTPException(status_code=400, detail="Missing MFA secret")

    totp = pyotp.TOTP(data.mfa_secret)

    uri = totp.provisioning_uri(
        name=data.email,
        issuer_name="RentVerse"
    )

    qr = qrcode.make(uri)
    buf = io.BytesIO()
    qr.save(buf, format="PNG")

    return {
        "qr_code": base64.b64encode(buf.getvalue()).decode()
    }


# =========================
# POST /auth/verify-otp
# =========================
@router.post("/verify-otp")
async def verify_otp(data: VerifyOtpRequest):
    """
    Node backend passes secret + OTP here
    """

    if not data.mfa_secret or not data.otp:
        raise HTTPException(status_code=400, detail="Missing OTP data")

    totp = pyotp.TOTP(data.mfa_secret)

    if not totp.verify(data.otp, valid_window=1):
        raise HTTPException(status_code=401, detail="Invalid OTP")

    return {
        "success": True,
        "message": "OTP verified"
    }
