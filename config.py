import os


class Config:
    # Flask Secret Key
    SECRET_KEY = os.environ.get("SECRET_KEY") or "supersecretkey"

    # MySQL Database Configuration
    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:bhav%402006@localhost:3306/freelancehub"

    # Disable modification tracking
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Upload Folder
    UPLOAD_FOLDER = "static/uploads"

    # Maximum Upload Size (16 MB)
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024

    # Allowed Upload Extensions
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

    # Session Configuration
    SESSION_PERMANENT = False
    SESSION_TYPE = "filesystem"

    # Pagination
    JOBS_PER_PAGE = 10

    # Platform Fee
    PLATFORM_FEE_PERCENT = 10

    # Debug Mode
    DEBUG = True