import discord
from discord.ext import commands
import json
import os

class Welcome(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.welcome_data = {}
        self.load_data()
    
    def load_data(self):
        """Încarcă datele din fișier"""
        if os.path.exists('welcome.json'):
            with open('welcome.json', 'r') as f:
                data = json.load(f)
                self.welcome_data = {int(k): v for k, v in data.items()}
    
    def save_data(self):
        """Salvează datele în fișier"""
        with open('welcome.json', 'w') as f:
            json.dump(self.welcome_data, f, indent=2)
    
    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        """Trimite mesaj de bun venit"""
        guild_id = str(member.guild.id)
        
        if guild_id in self.welcome_data:
            welcome_channel_id = self.welcome_data[guild_id].get('welcome_channel_id')
            welcome_message = self.welcome_data[guild_id].get('welcome_message', '👋 Bun venit {user} pe **{server}**!')
            
            if welcome_channel_id:
                channel = member.guild.get_channel(welcome_channel_id)
                if channel:
                    # Formatează mesajul
                    formatted = welcome_message.replace('{user}', member.mention)
                    formatted = formatted.replace('{server}', member.guild.name)
                    formatted = formatted.replace('{count}', str(len(member.guild.members)))
                    
                    embed = discord.Embed(
                        title=f"👋 Bun venit, {member.display_name}!",
                        description=formatted,
                        color=0x57f287
                    )
                    embed.set_thumbnail(url=member.display_avatar.url)
                    embed.add_field(name="📅 Cont creat", value=discord.utils.format_dt(member.created_at, 'D'), inline=True)
                    embed.add_field(name="👥 Membru #", value=str(len(member.guild.members)), inline=True)
                    embed.set_footer(text=f"ID: {member.id}")
                    
                    await channel.send(embed=embed)
    
    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        """Trimite mesaj de la revedere"""
        guild_id = str(member.guild.id)
        
        if guild_id in self.welcome_data:
            goodbye_channel_id = self.welcome_data[guild_id].get('goodbye_channel_id')
            goodbye_message = self.welcome_data[guild_id].get('goodbye_message', '😢 {user} a părăsit serverul...')
            
            if goodbye_channel_id:
                channel = member.guild.get_channel(goodbye_channel_id)
                if channel:
                    # Formatează mesajul
                    formatted = goodbye_message.replace('{user}', member.mention)
                    formatted = formatted.replace('{server}', member.guild.name)
                    formatted = formatted.replace('{count}', str(len(member.guild.members)))
                    
                    embed = discord.Embed(
                        title=f"👋 La revedere, {member.display_name}!",
                        description=formatted,
                        color=0xff0000
                    )
                    embed.set_thumbnail(url=member.display_avatar.url)
                    embed.add_field(name="📅 A stat de la", value=discord.utils.format_dt(member.joined_at, 'D') if member.joined_at else "Necunoscut", inline=True)
                    embed.add_field(name="👥 Membri rămași", value=str(len(member.guild.members)), inline=True)
                    
                    await channel.send(embed=embed)
    
    @commands.hybrid_group(name="welcome", description="👋 Setări Welcome System")
    @commands.has_permissions(manage_guild=True)
    async def welcome(self, ctx: commands.Context):
        if ctx.invoked_subcommand is None:
            embed = discord.Embed(
                title="👋 Welcome System - Status",
                color=0x57f287
            )
            
            guild_id = str(ctx.guild.id)
            if guild_id in self.welcome_data:
                welcome_channel_id = self.welcome_data[guild_id].get('welcome_channel_id')
                goodbye_channel_id = self.welcome_data[guild_id].get('goodbye_channel_id')
                
                welcome_channel = ctx.guild.get_channel(welcome_channel_id) if welcome_channel_id else None
                goodbye_channel = ctx.guild.get_channel(goodbye_channel_id) if goodbye_channel_id else None
                
                welcome_msg = self.welcome_data[guild_id].get('welcome_message', 'Nesetat')
                goodbye_msg = self.welcome_data[guild_id].get('goodbye_message', 'Nesetat')
                
                embed.add_field(
                    name="📥 Welcome",
                    value=f"**Canal:** {welcome_channel.mention if welcome_channel else '❌ Nesetat'}\n"
                          f"**Mesaj:** {welcome_msg[:50]}...",
                    inline=False
                )
                embed.add_field(
                    name="📤 Goodbye",
                    value=f"**Canal:** {goodbye_channel.mention if goodbye_channel else '❌ Nesetat'}\n"
                          f"**Mesaj:** {goodbye_msg[:50]}...",
                    inline=False
                )
            else:
                embed.description = "❌ Welcome system nu este configurat!"
            
            embed.add_field(
                name="📝 Comenzi disponibile",
                value="`!welcome setwelcome #canal` - Setează canalul de welcome\n"
                      "`!welcome setgoodbye #canal` - Setează canalul de goodbye\n"
                      "`!welcome welcome_msg [mesaj]` - Setează mesajul de welcome\n"
                      "`!welcome goodbye_msg [mesaj]` - Setează mesajul de goodbye\n"
                      "`!welcome test` - Testează mesajele\n"
                      "`!welcome reset` - Resetează toate setările",
                inline=False
            )
            
            embed.add_field(
                name="🔤 Variabile disponibile",
                value="`{user}` - Menționează utilizatorul\n"
                      "`{server}` - Numele serverului\n"
                      "`{count}` - Numărul total de membri",
                inline=False
            )
            
            await ctx.send(embed=embed)
    
    @welcome.command(name="setwelcome", description="Setează canalul pentru mesaje de bun venit")
    async def welcome_setwelcome(self, ctx: commands.Context, channel: discord.TextChannel):
        guild_id = str(ctx.guild.id)
        
        if guild_id not in self.welcome_data:
            self.welcome_data[guild_id] = {}
        
        self.welcome_data[guild_id]['welcome_channel_id'] = channel.id
        self.save_data()
        
        embed = discord.Embed(
            title="✅ Canal Welcome Setat",
            description=f"Mesajele de bun venit vor fi trimise în {channel.mention}",
            color=0x57f287
        )
        await ctx.send(embed=embed)
    
    @welcome.command(name="setgoodbye", description="Setează canalul pentru mesaje de la revedere")
    async def welcome_setgoodbye(self, ctx: commands.Context, channel: discord.TextChannel):
        guild_id = str(ctx.guild.id)
        
        if guild_id not in self.welcome_data:
            self.welcome_data[guild_id] = {}
        
        self.welcome_data[guild_id]['goodbye_channel_id'] = channel.id
        self.save_data()
        
        embed = discord.Embed(
            title="✅ Canal Goodbye Setat",
            description=f"Mesajele de la revedere vor fi trimise în {channel.mention}",
            color=0x57f287
        )
        await ctx.send(embed=embed)
    
    @welcome.command(name="welcome_msg", description="Setează mesajul de bun venit")
    async def welcome_welcome_msg(self, ctx: commands.Context, *, message: str):
        guild_id = str(ctx.guild.id)
        
        if guild_id not in self.welcome_data:
            self.welcome_data[guild_id] = {}
        
        self.welcome_data[guild_id]['welcome_message'] = message
        self.save_data()
        
        embed = discord.Embed(
            title="✅ Mesaj Welcome Setat",
            description=f"**Mesaj:** {message}",
            color=0x57f287
        )
        await ctx.send(embed=embed)
    
    @welcome.command(name="goodbye_msg", description="Setează mesajul de la revedere")
    async def welcome_goodbye_msg(self, ctx: commands.Context, *, message: str):
        guild_id = str(ctx.guild.id)
        
        if guild_id not in self.welcome_data:
            self.welcome_data[guild_id] = {}
        
        self.welcome_data[guild_id]['goodbye_message'] = message
        self.save_data()
        
        embed = discord.Embed(
            title="✅ Mesaj Goodbye Setat",
            description=f"**Mesaj:** {message}",
            color=0x57f287
        )
        await ctx.send(embed=embed)
    
    @welcome.command(name="test", description="Testează mesajele configurate")
    async def welcome_test(self, ctx: commands.Context):
        """Simulează un join și un leave pentru testare"""
        guild_id = str(ctx.guild.id)
        
        if guild_id not in self.welcome_data:
            await ctx.send("❌ Welcome system nu este configurat!")
            return
        
        # Testează welcome
        welcome_channel_id = self.welcome_data[guild_id].get('welcome_channel_id')
        if welcome_channel_id:
            channel = ctx.guild.get_channel(welcome_channel_id)
            if channel:
                await self.on_member_join(ctx.author)
                await ctx.send(f"✅ Test welcome trimis în {channel.mention}", delete_after=5)
            else:
                await ctx.send("❌ Canalul de welcome nu mai există!")
        else:
            await ctx.send("❌ Canalul de welcome nu este setat!")
        
        # Testează goodbye
        goodbye_channel_id = self.welcome_data[guild_id].get('goodbye_channel_id')
        if goodbye_channel_id:
            channel = ctx.guild.get_channel(goodbye_channel_id)
            if channel:
                await self.on_member_remove(ctx.author)
                await ctx.send(f"✅ Test goodbye trimis în {channel.mention}", delete_after=5)
            else:
                await ctx.send("❌ Canalul de goodbye nu mai există!")
        else:
            await ctx.send("❌ Canalul de goodbye nu este setat!")
    
    @welcome.command(name="reset", description="Resetează toate setările welcome")
    async def welcome_reset(self, ctx: commands.Context):
        guild_id = str(ctx.guild.id)
        
        if guild_id in self.welcome_data:
            del self.welcome_data[guild_id]
            self.save_data()
            embed = discord.Embed(
                title="🔄 Welcome System Resetat",
                description="Toate setările au fost șterse!",
                color=0xff0000
            )
        else:
            embed = discord.Embed(
                title="❌ Nimic de resetat",
                description="Welcome system nu era configurat!",
                color=0xff0000
            )
        
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Welcome(bot))