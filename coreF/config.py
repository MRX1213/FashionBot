from starlette.config import Config

config = Config('.env')   # This is a config file that configs tokens and IDs that located in .env file (not provided)
BOT_TOKEN = config('EE_BOT_TOKEN', cast=str, default='')
ADMIN_ID = config('EE_ADMIN_ID', cast=str, default='')
