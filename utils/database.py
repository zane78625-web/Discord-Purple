import aiosqlite
import asyncio
from datetime import datetime
from typing import Optional, List, Tuple

class Database:
    def __init__(self, db_path: str = "database.db"):
        self.db_path = db_path
    
    async def init(self):
        """Inițializează tabelele bazei de date"""
        async with aiosqlite.connect(self.db_path) as db:
            # Tabel pentru leveling
            await db.execute('''
                CREATE TABLE IF NOT EXISTS levels (
                    user_id INTEGER,
                    guild_id INTEGER,
                    xp INTEGER DEFAULT 0,
                    level INTEGER DEFAULT 1,
                    PRIMARY KEY (user_id, guild_id)
                )
            ''')
            
            # Tabel pentru tickete
            await db.execute('''
                CREATE TABLE IF NOT EXISTS tickets (
                    channel_id INTEGER PRIMARY KEY,
                    guild_id INTEGER,
                    user_id INTEGER,
                    created_at TIMESTAMP,
                    closed BOOLEAN DEFAULT FALSE
                )
            ''')
            
            # Tabel pentru giveaway-uri
            await db.execute('''
                CREATE TABLE IF NOT EXISTS giveaways (
                    message_id INTEGER PRIMARY KEY,
                    channel_id INTEGER,
                    guild_id INTEGER,
                    prize TEXT,
                    winners INTEGER,
                    end_time TIMESTAMP,
                    ended BOOLEAN DEFAULT FALSE
                )
            ''')
            
            # Tabel pentru warn-uri
            await db.execute('''
                CREATE TABLE IF NOT EXISTS warns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    guild_id INTEGER,
                    moderator_id INTEGER,
                    reason TEXT,
                    timestamp TIMESTAMP
                )
            ''')
            
            await db.commit()
    
       # --- LEVELING ---
    async def add_xp(self, user_id: int, guild_id: int, xp: int = 10):
        async with aiosqlite.connect(self.db_path) as db:
            # Prima dată verifică dacă există
            cursor = await db.execute(
                'SELECT xp, level FROM levels WHERE user_id = ? AND guild_id = ?',
                (user_id, guild_id)
            )
            row = await cursor.fetchone()
            
            if row is None:
                # Inserează nou
                await db.execute(
                    'INSERT INTO levels (user_id, guild_id, xp, level) VALUES (?, ?, ?, ?)',
                    (user_id, guild_id, xp, 1)
                )
                xp_total = xp
                level = 1
            else:
                # Update existent
                xp_current, level = row
                xp_total = xp_current + xp
                await db.execute(
                    'UPDATE levels SET xp = ? WHERE user_id = ? AND guild_id = ?',
                    (xp_total, user_id, guild_id)
                )
            
            # Verifică level up
            xp_needed = level * 100
            leveled_up = False
            
            while xp_total >= xp_needed:
                level += 1
                xp_total -= xp_needed
                xp_needed = level * 100
                leveled_up = True
            
            if leveled_up:
                await db.execute(
                    'UPDATE levels SET xp = ?, level = ? WHERE user_id = ? AND guild_id = ?',
                    (xp_total, level, user_id, guild_id)
                )
            
            await db.commit()
            return level, leveled_up
    
    async def get_level(self, user_id: int, guild_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute('''
                SELECT xp, level FROM levels WHERE user_id = ? AND guild_id = ?
            ''', (user_id, guild_id))
            row = await cursor.fetchone()
            return row if row else (0, 1)
    
    async def get_leaderboard(self, guild_id: int, limit: int = 10):
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute('''
                SELECT user_id, xp, level FROM levels
                WHERE guild_id = ?
                ORDER BY xp DESC LIMIT ?
            ''', (guild_id, limit))
            return await cursor.fetchall()
    
    # --- TICKETS ---
    async def create_ticket(self, channel_id: int, guild_id: int, user_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute('''
                INSERT INTO tickets (channel_id, guild_id, user_id, created_at)
                VALUES (?, ?, ?, ?)
            ''', (channel_id, guild_id, user_id, datetime.now()))
            await db.commit()
    
    async def close_ticket(self, channel_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute('''
                UPDATE tickets SET closed = TRUE WHERE channel_id = ?
            ''', (channel_id,))
            await db.commit()
    
    async def get_ticket(self, channel_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute('''
                SELECT * FROM tickets WHERE channel_id = ?
            ''', (channel_id,))
            return await cursor.fetchone()
    
    # --- GIVEAWAY ---
    async def create_giveaway(self, message_id: int, channel_id: int, guild_id: int, 
                              prize: str, winners: int, end_time: datetime):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute('''
                INSERT INTO giveaways (message_id, channel_id, guild_id, prize, winners, end_time)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (message_id, channel_id, guild_id, prize, winners, end_time))
            await db.commit()
    
    async def get_active_giveaways(self):
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute('''
                SELECT * FROM giveaways WHERE ended = FALSE AND end_time > ?
            ''', (datetime.now(),))
            return await cursor.fetchall()
    
    async def end_giveaway(self, message_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute('''
                UPDATE giveaways SET ended = TRUE WHERE message_id = ?
            ''', (message_id,))
            await db.commit()
    
    # --- WARNS ---
    async def add_warn(self, user_id: int, guild_id: int, moderator_id: int, reason: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute('''
                INSERT INTO warns (user_id, guild_id, moderator_id, reason, timestamp)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, guild_id, moderator_id, reason, datetime.now()))
            await db.commit()
    
    async def get_warns(self, user_id: int, guild_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute('''
                SELECT * FROM warns WHERE user_id = ? AND guild_id = ?
                ORDER BY timestamp DESC
            ''', (user_id, guild_id))
            return await cursor.fetchall()
    
    async def clear_warns(self, user_id: int, guild_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute('''
                DELETE FROM warns WHERE user_id = ? AND guild_id = ?
            ''', (user_id, guild_id))
            await db.commit()