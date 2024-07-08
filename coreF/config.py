from starlette.config import Config

config = Config('.env')
BOT_TOKEN = config('EE_BOT_TOKEN', cast=str, default='')
ADMIN_ID = config('EE_ADMIN_ID', cast=str, default='')
