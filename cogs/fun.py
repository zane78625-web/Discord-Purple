import discord
from discord.ext import commands
import random
import asyncio
from datetime import datetime

class Fun(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.hybrid_command(name="8ball", description="🎱 Întreabă bila magică")
    async def eight_ball(self, ctx: commands.Context, *, intrebare: str):
        raspunsuri = [
            "🎱 Este sigur.", "🎱 Este decis așa.", "🎱 Fără îndoială.", 
            "🎱 Da, categoric.", "🎱 Poți conta pe asta.", "🎱 După cum văd eu, da.",
            "🎱 Cel mai probabil.", "🎱 Perspective bune.", "🎱 Semnele indică da.",
            "🎱 Răspuns neclar, încearcă din nou.", "🎱 Întreabă din nou mai târziu.",
            "🎱 Mai bine nu-ți spun acum.", "🎱 Nu pot prezice acum.",
            "🎱 Concentrează-te și întreabă din nou.", "🎱 Nu conta pe asta.",
            "🎱 Răspunsul meu este nu.", "🎱 Sursele mele spun nu.",
            "🎱 Perspective nu prea bune.", "🎱 Foarte îndoielnic."
        ]
        embed = discord.Embed(
            title="🎱 8Ball Magic",
            description=f"**Întrebare:** {intrebare}\n**Răspuns:** {random.choice(raspunsuri)}",
            color=0x9b59b6
        )
        await ctx.send(embed=embed)
    
    @commands.hybrid_command(name="coinflip", description="🪙 Dă cu banul")
    async def coinflip(self, ctx: commands.Context):
        rezultat = random.choice(["Cap", "Pajură"])
        emoji = "🪙" if rezultat == "Cap" else "🪙"
        embed = discord.Embed(
            title="🪙 Coin Flip",
            description=f"**Rezultat:** {emoji} {rezultat}!",
            color=0xf1c40f
        )
        await ctx.send(embed=embed)
    
    @commands.hybrid_command(name="roll", description="🎲 Aruncă zarul")
    async def roll(self, ctx: commands.Context, zar: str = "1d6"):
        try:
            numar, fete = zar.lower().split('d')
            numar = int(numar)
            fete = int(fete)
            
            if numar > 10 or fete > 100:
                await ctx.send("❌ Maxim 10 zaruri și 100 de fețe!")
                return
            
            rezultate = [random.randint(1, fete) for _ in range(numar)]
            total = sum(rezultate)
            
            embed = discord.Embed(
                title="🎲 Roll Dice",
                description=f"**Zar:** {zar}\n"
                           f"**Rezultate:** {', '.join(map(str, rezultate))}\n"
                           f"**Total:** {total}",
                color=0xe67e22
            )
            await ctx.send(embed=embed)
        except:
            await ctx.send("❌ Format invalid! Folosește: 2d6, 1d20, etc.")
    
    @commands.hybrid_command(name="meme", description="😂 Meme aleatoriu")
    async def meme(self, ctx: commands.Context):
        # Poți adăuga API pentru meme-uri reale
        meme_list = [
            ("https://i.imgflip.com/2/30b1gx.jpg", "Când încerci să faci debug la 3 dimineața"),
            ("https://i.imgflip.com/2/1bij.jpg", "Când clientul vrea 'doar o mică modificare'"),
            ("https://i.imgflip.com/2/1ihzfe.jpg", "Eu: *scriu cod 8 ore*\nCodul: Error line 1"),
        ]
        img_url, caption = random.choice(meme_list)
        
        embed = discord.Embed(title="😂 Meme", description=caption, color=0x3498db)
        embed.set_image(url=img_url)
        await ctx.send(embed=embed)
    
    @commands.hybrid_command(name="ship", description="💕 Ship-uiește doi utilizatori")
    async def ship(self, ctx: commands.Context, user1: discord.Member, user2: discord.Member = None):
        if user2 is None:
            user2 = ctx.author
        
        love_score = random.randint(0, 100)
        
        if love_score < 20:
            status = "💔 Nici o șansă..."
            emoji = "💔"
        elif love_score < 40:
            status = "💛 Poate ca prieteni..."
            emoji = "💛"
        elif love_score < 60:
            status = "💚 Ceva chimie..."
            emoji = "💚"
        elif love_score < 80:
            status = "💙 Merge treaba!"
            emoji = "💙"
        elif love_score < 95:
            status = "💜 Suflete pereche!"
            emoji = "💜"
        else:
            status = "❤️ LOVE STORY! ❤️"
            emoji = "❤️"
        
        embed = discord.Embed(
            title="💕 SHIP CALCULATOR",
            description=f"{user1.mention} {emoji} {user2.mention}\n\n"
                       f"**Compatibilitate:** {love_score}%\n"
                       f"**Status:** {status}",
            color=0xff69b4
        )
        await ctx.send(embed=embed)
    
    @commands.hybrid_command(name="hug", description="🤗 Îmbrățișează pe cineva")
    async def hug(self, ctx: commands.Context, user: discord.Member):
        gifs = [
            "https://media.tenor.com/4o3Ykld3ZvEAAAAC/anime-hug.gif",
            "https://media.tenor.com/8oW5a7W4k8QAAAAC/hug-anime.gif",
            "https://media.tenor.com/1L7yx8o5h2wAAAAC/anime-hug.gif",
        ]
        embed = discord.Embed(
            title="🤗 Hug!",
            description=f"{ctx.author.mention} îl îmbrățișează pe {user.mention}!",
            color=0xff69b4
        )
        embed.set_image(url=random.choice(gifs))
        await ctx.send(embed=embed)
    
    @commands.hybrid_command(name="slap", description="👋 Pălmuiește pe cineva")
    async def slap(self, ctx: commands.Context, user: discord.Member):
        gifs = [
            "https://media.tenor.com/Ws6Dm1ZW_vMAAAAC/anime-slap.gif",
            "https://media.tenor.com/eU5H6GbVjrcAAAAC/anime-slap.gif",
        ]
        embed = discord.Embed(
            title="👋 Slap!",
            description=f"{ctx.author.mention} l-a pălmuit pe {user.mention}!",
            color=0xff0000
        )
        embed.set_image(url=random.choice(gifs))
        await ctx.send(embed=embed)
    
    @commands.hybrid_command(name="kiss", description="💋 Sărută pe cineva")
    async def kiss(self, ctx: commands.Context, user: discord.Member):
        gifs = [
            "https://media.tenor.com/wDYWzpOTKgQAAAAC/anime-kiss.gif",
            "https://media.tenor.com/5D0oQ0R22rYAAAAC/anime-kiss.gif",
        ]
        embed = discord.Embed(
            title="💋 Kiss!",
            description=f"{ctx.author.mention} l-a sărutat pe {user.mention}!",
            color=0xff69b4
        )
        embed.set_image(url=random.choice(gifs))
        await ctx.send(embed=embed)
    
    @commands.hybrid_command(name="avatar", description="🖼️ Afișează avatarul unui utilizator")
    async def avatar(self, ctx: commands.Context, user: discord.Member = None):
        if user is None:
            user = ctx.author
        
        embed = discord.Embed(
            title=f"🖼️ Avatar - {user.display_name}",
            color=user.color if user.color.value != 0 else 0x5865f2
        )
        embed.set_image(url=user.display_avatar.url)
        embed.add_field(name="URL", value=f"[Click aici]({user.display_avatar.url})")
        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Fun(bot))