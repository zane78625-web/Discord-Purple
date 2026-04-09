import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv('DISCORD_TOKEN')
PREFIX = os.getenv('PREFIX', '!')

# Culori pentru embed-uri
COLORS = {
    'default': 0x5865F2,
    'success': 0x57F287,
    'error': 0xED4245,
    'warning': 0xFEE75C,
    'info': 0x5865F2
}

# Canale (adaugă ID-urile după ce creezi canalele pe server)
CHANNELS = {
    'welcome': None,  # ID canal welcome
    'logs': None,     # ID canal logs
    'level_up': None  # ID canal level up
}

# Roluri (adaugă ID-urile după ce creezi rolurile pe server)
ROLES = {
    'muted': None,    # ID rol muted
    'autorole': None  # ID rol auto-rolă
}

# Categorie ticket
TICKET_CATEGORY_ID = None  # ID categorie ticket

# Roluri care pot vedea/modera tickete
TICKET_STAFF_ROLES = []  # Listă de ID-uri roluri