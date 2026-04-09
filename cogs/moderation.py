import discord
from discord.ext import commands
from datetime import datetime, timedelta

class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.hybrid_command(name="clear", aliases=["purge"], description="🧹 Șterge mesaje")
    @commands.has_permissions(manage_messages=True)
    async def clear(self, ctx: commands.Context, amount: int = 10):
        if amount > 100:
            await ctx.send("❌ Maxim 100 de mesaje!")
            return
        
        deleted = await ctx.channel.purge(limit=amount + 1)
        
        embed = discord.Embed(
            title="🧹 Mesaje șterse",
            description=f"✅ {len(deleted)-1} mesaje au fost șterse!",
            color=0x57f287
        )
        msg = await ctx.send(embed=embed)
        await asyncio.sleep(3)
        await msg.delete()
    
    @commands.hybrid_command(name="kick", description="👢 Dă afară un membru")
    @commands.has_permissions(kick_members=True)
    async def kick(self, ctx: commands.Context, member: discord.Member, *, reason: str = "Nespecificat"):
        if member.top_role >= ctx.author.top_role and ctx.author != ctx.guild.owner:
            await ctx.send("❌ Nu poți da afară acest membru!")
            return
        
        embed = discord.Embed(
            title="👢 Membru dat afară",
            description=f"**Membru:** {member.mention}\n"
                       f"**Moderator:** {ctx.author.mention}\n"
                       f"**Motiv:** {reason}",
            color=0xff0000
        )
        
        try:
            await member.send(f"Ai fost dat afară din **{ctx.guild.name}**\nMotiv: {reason}")
        except:
            pass
        
        await member.kick(reason=reason)
        await ctx.send(embed=embed)
    
    @commands.hybrid_command(name="ban", description="🔨 Banează un membru")
    @commands.has_permissions(ban_members=True)
    async def ban(self, ctx: commands.Context, member: discord.Member, *, reason: str = "Nespecificat"):
        if member.top_role >= ctx.author.top_role and ctx.author != ctx.guild.owner:
            await ctx.send("❌ Nu poți bana acest membru!")
            return
        
        embed = discord.Embed(
            title="🔨 Membru banat",
            description=f"**Membru:** {member.mention}\n"
                       f"**Moderator:** {ctx.author.mention}\n"
                       f"**Motiv:** {reason}",
            color=0xff0000
        )
        
        try:
            await member.send(f"Ai fost banat din **{ctx.guild.name}**\nMotiv: {reason}")
        except:
            pass
        
        await member.ban(reason=reason)
        await ctx.send(embed=embed)
    
    @commands.hybrid_command(name="warn", description="⚠️ Avertizează un membru")
    @commands.has_permissions(moderate_members=True)
    async def warn(self, ctx: commands.Context, member: discord.Member, *, reason: str):
        db = self.bot.db
        await db.add_warn(member.id, ctx.guild.id, ctx.author.id, reason)
        
        warns = await db.get_warns(member.id, ctx.guild.id)
        
        embed = discord.Embed(
            title="⚠️ Avertisment",
            description=f"**Membru:** {member.mention}\n"
                       f"**Moderator:** {ctx.author.mention}\n"
                       f"**Motiv:** {reason}\n"
                       f"**Total avertismente:** {len(warns)}",
            color=0xf1c40f
        )
        await ctx.send(embed=embed)
        
        try:
            await member.send(f"Ai primit un avertisment în **{ctx.guild.name}**\nMotiv: {reason}")
        except:
            pass
    
    @commands.hybrid_command(name="warns", description="📋 Vezi avertismentele unui membru")
    @commands.has_permissions(moderate_members=True)
    async def warns(self, ctx: commands.Context, member: discord.Member):
        db = self.bot.db
        warns = await db.get_warns(member.id, ctx.guild.id)
        
        if not warns:
            await ctx.send(f"✅ {member.mention} nu are avertismente!")
            return
        
        embed = discord.Embed(
            title=f"📋 Avertismente - {member.display_name}",
            color=0xf1c40f
        )
        
        for i, warn in enumerate(warns[:10], 1):
            moderator = ctx.guild.get_member(warn[3])
            date = datetime.fromisoformat(str(warn[5]))
            embed.add_field(
                name=f"Avertisment #{i}",
                value=f"**Moderator:** {moderator.mention if moderator else 'Necunoscut'}\n"
                      f"**Motiv:** {warn[4]}\n"
                      f"**Data:** {discord.utils.format_dt(date, 'R')}",
                inline=False
            )
        
        await ctx.send(embed=embed)
    
    @commands.hybrid_command(name="clearwarns", description="🗑️ Șterge avertismentele unui membru")
    @commands.has_permissions(administrator=True)
    async def clearwarns(self, ctx: commands.Context, member: discord.Member):
        db = self.bot.db
        await db.clear_warns(member.id, ctx.guild.id)
        
        embed = discord.Embed(
            title="🗑️ Avertismente șterse",
            description=f"Avertismentele lui {member.mention} au fost șterse!",
            color=0x57f287
        )
        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Moderation(bot))