import discord
from discord.ext import commands
import asyncio
from datetime import datetime

class Utility(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.hybrid_command(name="ping", description="🏓 Verifică latența botului")
    async def ping(self, ctx: commands.Context):
        latency = round(self.bot.latency * 1000)
        
        embed = discord.Embed(
            title="🏓 Pong!",
            description=f"**Latență:** {latency}ms",
            color=0x57f287 if latency < 100 else 0xf1c40f if latency < 200 else 0xff0000
        )
        await ctx.send(embed=embed)
    
    @commands.hybrid_command(name="serverinfo", aliases=["si"], description="ℹ️ Informații despre server")
    async def serverinfo(self, ctx: commands.Context):
        guild = ctx.guild
        
        # Numără membrii
        total_members = guild.member_count
        online_members = len([m for m in guild.members if m.status != discord.Status.offline])
        bots = len([m for m in guild.members if m.bot])
        humans = total_members - bots
        
        # Calculează data creării
        created_at = discord.utils.format_dt(guild.created_at, 'F')
        
        embed = discord.Embed(
            title=f"ℹ️ {guild.name}",
            description=guild.description or "Fără descriere",
            color=0x5865f2
        )
        
        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)
        
        embed.add_field(name="👑 Owner", value=guild.owner.mention, inline=True)
        embed.add_field(name="📅 Creat la", value=created_at, inline=True)
        embed.add_field(name="🆔 ID", value=guild.id, inline=True)
        
        embed.add_field(
            name="👥 Membri",
            value=f"**Total:** {total_members}\n"
                  f"**Online:** {online_members}\n"
                  f"**Oameni:** {humans}\n"
                  f"**Boți:** {bots}",
            inline=True
        )
        
        embed.add_field(
            name="📊 Canale",
            value=f"**Text:** {len(guild.text_channels)}\n"
                  f"**Voice:** {len(guild.voice_channels)}\n"
                  f"**Categorii:** {len(guild.categories)}",
            inline=True
        )
        
        embed.add_field(
            name="🎭 Roluri",
            value=f"**Total:** {len(guild.roles)}\n"
                  f"**Boost Level:** {guild.premium_tier}",
            inline=True
        )
        
        await ctx.send(embed=embed)
    
    @commands.hybrid_command(name="userinfo", aliases=["ui"], description="👤 Informații despre un utilizator")
    async def userinfo(self, ctx: commands.Context, user: discord.Member = None):
        if user is None:
            user = ctx.author
        
        created_at = discord.utils.format_dt(user.created_at, 'F')
        joined_at = discord.utils.format_dt(user.joined_at, 'F')
        
        embed = discord.Embed(
            title=f"👤 {user.display_name}",
            color=user.color if user.color.value != 0 else 0x5865f2
        )
        embed.set_thumbnail(url=user.display_avatar.url)
        
        embed.add_field(name="📝 Nume", value=user.name, inline=True)
        embed.add_field(name="🆔 ID", value=user.id, inline=True)
        embed.add_field(name="🤖 Bot", value="Da" if user.bot else "Nu", inline=True)
        
        embed.add_field(name="📅 Cont creat", value=created_at, inline=True)
        embed.add_field(name="📥 S-a alăturat", value=joined_at, inline=True)
        
        # Roluri
        roles = [role.mention for role in user.roles[1:][:10]]
        roles_text = ", ".join(roles) if roles else "Niciun rol"
        if len(user.roles) > 11:
            roles_text += f" +{len(user.roles) - 11} roluri"
        
        embed.add_field(name=f"🎭 Roluri ({len(user.roles)-1})", value=roles_text, inline=False)
        
        await ctx.send(embed=embed)
    
    @commands.hybrid_command(name="poll", description="📊 Creează un sondaj")
    @commands.has_permissions(manage_messages=True)
    async def poll(self, ctx: commands.Context, *, question_and_options: str):
        """
        Creează un sondaj cu opțiuni
        
        **Exemplu:**
        `!poll "Ce joc vreți să jucăm?" "Minecraft" "Valorant" "CSGO"`
        """
        
        parts = question_and_options.split('"')
        parts = [p.strip() for p in parts if p.strip()]
        
        if len(parts) < 3:
            await ctx.send("❌ Format invalid! Folosește: `!poll \"Întrebare\" \"Opțiune1\" \"Opțiune2\"`")
            return
        
        question = parts[0]
        options = parts[1:]
        
        if len(options) > 10:
            await ctx.send("❌ Maxim 10 opțiuni!")
            return
        
        emojis = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
        
        embed = discord.Embed(
            title="📊 Sondaj",
            description=f"**{question}**\n\n" + "\n".join([f"{emojis[i]} {opt}" for i, opt in enumerate(options)]),
            color=0x3498db
        )
        embed.set_footer(text=f"Creat de {ctx.author.name}")
        
        msg = await ctx.send(embed=embed)
        
        for i in range(len(options)):
            await msg.add_reaction(emojis[i])
    
    @commands.hybrid_command(name="remind", description="⏰ Setează un reminder")
    async def remind(self, ctx: commands.Context, timp: str, *, mesaj: str):
        """
        Setează un reminder
        
        **Exemplu:**
        `!remind 10m Verifică oven-ul`
        """
        
        seconds = 0
        if timp.endswith('s'):
            seconds = int(timp[:-1])
        elif timp.endswith('m'):
            seconds = int(timp[:-1]) * 60
        elif timp.endswith('h'):
            seconds = int(timp[:-1]) * 3600
        elif timp.endswith('d'):
            seconds = int(timp[:-1]) * 86400
        
        if seconds == 0:
            await ctx.send("❌ Format timp invalid! Folosește: 10s, 5m, 2h, 1d")
            return
        
        await ctx.send(f"✅ Reminder setat pentru **{timp}**!")
        
        await asyncio.sleep(seconds)
        
        embed = discord.Embed(
            title="⏰ Reminder",
            description=mesaj,
            color=0xf1c40f
        )
        await ctx.send(f"{ctx.author.mention}", embed=embed)

async def setup(bot):
    await bot.add_cog(Utility(bot))