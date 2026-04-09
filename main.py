import discord
from discord.ext import commands
import asyncio
import os
import logging
from config import TOKEN, PREFIX
from utils.database import Database
import sys
import os

# Patch pentru Python 3.13+ (audioop lipsă)
if sys.version_info >= (3, 13):
    try:
        import audioop
    except ImportError:
        import audioop_lts as audioop
        sys.modules['audioop'] = audioop_lts

# Restul importurilor...
import discord
from discord.ext import commands
# ...

# Configurare logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('discord_bot')

class Bot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.all()
        super().__init__(
            command_prefix=PREFIX,
            intents=intents,
            help_command=None,
            case_insensitive=True
        )
        self.db = Database()
        
    async def setup_hook(self):
        """Încarcă toate cog-urile și inițializează baza de date"""
        await self.db.init()
        
        # Lista de cog-uri
        cogs = [
            'cogs.tickets',
            'cogs.autorole',
            'cogs.giveaway',
            'cogs.dm_all',
            'cogs.moderation',
            'cogs.welcome',
            'cogs.leveling',
            'cogs.fun',
            'cogs.utility'
        ]
        
        for cog in cogs:
            try:
                await self.load_extension(cog)
                logger.info(f'✅ Încărcat {cog}')
            except Exception as e:
                logger.error(f'❌ Eroare la încărcarea {cog}: {e}')
        
        # Sincronizează comenzile slash
        await self.tree.sync()
        logger.info('✅ Comenzi slash sincronizate')
    
    async def on_ready(self):
        """Eveniment apelat când botul este pornit"""
        logger.info(f'✅ Bot conectat ca {self.user.name}#{self.user.discriminator}')
        logger.info(f'📊 Botul este în {len(self.guilds)} servere')
        
        # Status personalizat
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name=f"{PREFIX}help | {len(self.guilds)} servere"
            ),
            status=discord.Status.online
        )
        
        # Verifică giveaway-urile active
        self.loop.create_task(self.check_giveaways())
    
    async def check_giveaways(self):
        """Verifică constant giveaway-urile active"""
        await self.wait_until_ready()
        while not self.is_closed():
            try:
                active_giveaways = await self.db.get_active_giveaways()
                for gw in active_giveaways:
                    giveaway_cog = self.get_cog('Giveaway')
                    if giveaway_cog:
                        await giveaway_cog.check_giveaway(gw)
                await asyncio.sleep(30)
            except Exception as e:
                logger.error(f'Eroare la verificarea giveaway-urilor: {e}')
                await asyncio.sleep(30)

# Rulează botul
if __name__ == '__main__':
    bot = Bot()
    bot.run(TOKEN)