import discord
from discord.ext import commands
import random
import asyncio
from datetime import datetime, timedelta

class Leveling(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.cooldowns = {}
    
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot:
            return
        
        # Cooldown pentru XP
        user_id = message.author.id
        now = datetime.now()
        
        if user_id in self.cooldowns:
            if now < self.cooldowns[user_id]:
                return
        
        self.cooldowns[user_id] = now + timedelta(seconds=60)
        
        # Calculează XP
        xp_gained = random.randint(10, 25)
        
        # Adaugă XP în baza de date
        db = self.bot.db
        new_level, leveled_up = await db.add_xp(user_id, message.guild.id, xp_gained)
        
        if leveled_up:
            # Anunță level up
            embed = discord.Embed(
                title="🎉 LEVEL UP!",
                description=f"{message.author.mention} a ajuns la **nivelul {new_level}**!",
                color=0xf1c40f
            )
            
            # Verifică dacă există un canal special pentru level up
            await message.channel.send(embed=embed)
    
    @commands.hybrid_command(name="rank", description="📊 Vezi nivelul tău sau al altcuiva")
    async def rank(self, ctx: commands.Context, user: discord.Member = None):
        if user is None:
            user = ctx.author
        
        db = self.bot.db
        xp, level = await db.get_level(user.id, ctx.guild.id)
        
        xp_needed = level * 100
        progress = (xp / xp_needed) * 100
        
        # Creează bara de progres
        bar_length = 20
        filled = int(bar_length * progress // 100)
        bar = '█' * filled + '░' * (bar_length - filled)
        
        embed = discord.Embed(
            title=f"📊 Rank - {user.display_name}",
            color=user.color if user.color.value != 0 else 0x5865f2
        )
        embed.set_thumbnail(url=user.display_avatar.url)
        embed.add_field(
            name="📈 Statistici",
            value=f"**Nivel:** {level}\n"
                  f"**XP:** {xp}/{xp_needed}\n"
                  f"**Progres:** [{bar}] {progress:.1f}%",
            inline=False
        )
        
        await ctx.send(embed=embed)
    
    @commands.hybrid_command(name="leaderboard", aliases=["lb"], description="🏆 Top membri după nivel")
    async def leaderboard(self, ctx: commands.Context):
        db = self.bot.db
        top_users = await db.get_leaderboard(ctx.guild.id, 10)
        
        if not top_users:
            await ctx.send("❌ Nu există date pentru leaderboard încă!")
            return
        
        embed = discord.Embed(
            title=f"🏆 Leaderboard - {ctx.guild.name}",
            color=0xf1c40f
        )
        
        description = ""
        medals = ["🥇", "🥈", "🥉"]
        
        for i, (user_id, xp, level) in enumerate(top_users):
            user = ctx.guild.get_member(user_id)
            if user:
                medal = medals[i] if i < 3 else f"**{i+1}.**"
                description += f"{medal} {user.mention} - Nivel {level} ({xp} XP)\n"
        
        embed.description = description
        embed.set_footer(text=f"Total membri în top: {len(top_users)}")
        
        await ctx.send(embed=embed)
    
    @commands.hybrid_command(name="resetlevel", description="🔄 Resetează nivelul unui utilizator")
    @commands.has_permissions(administrator=True)
    async def reset_level(self, ctx: commands.Context, user: discord.Member):
        db = self.bot.db
        
        # Resetează nivelul (va trebui să adaugi metoda în database.py)
        await db.execute('''
            DELETE FROM levels WHERE user_id = ? AND guild_id = ?
        ''', (user.id, ctx.guild.id))
        await db.commit()
        
        embed = discord.Embed(
            title="🔄 Nivel Resetat",
            description=f"Nivelul lui {user.mention} a fost resetat!",
            color=0xff0000
        )
        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Leveling(bot))