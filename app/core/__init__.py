from passlib.context import CryptContext
import hashlib
import logging
import bcrypt

logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=['bcrypt'], deprecated="auto")



def hash_password(password: str) -> str:
    logger.info(f"Hashing password called : Starting hashing Password")
    try:
        # Pre-hash with SHA-256 to ensure fixed length (64 chars = well under 72 bytes)
        # This prevents bcrypt 5.0.0+ ValueError for passwords longer than 72 bytes
        logger.info(f"Password length {len(password.encode('utf-8'))} ")
        sha256_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
        hashed = pwd_context.hash(sha256_hash)
        logger.info(f"Password Hashed Successfully using passlib")
        return hashed
    except Exception as e:
        logger.error(f"Error hashing password: {str(e)}")
        raise

def verify_password(plain_password: str, hashedpassword: str) -> bool:
    logger.info("Verification Function Called : Starting Password verification")
    try:
        # Pre-hash with SHA-256 to match the hashing process
        sha256_hash = hashlib.sha256(plain_password.encode('utf-8')).hexdigest()
        is_valid = pwd_context.verify(sha256_hash, hashedpassword)
        logger.info("Password verification completed")
        return is_valid
    except Exception as e:
        logger.error(f"Error verifying password: {str(e)}")
        return False

