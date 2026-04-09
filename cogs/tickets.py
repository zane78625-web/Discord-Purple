import discord
from discord.ext import commands
import asyncio
import os
from datetime import datetime

class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(label="📩 Deschide Ticket", style=discord.ButtonStyle.green, custom_id="create_ticket")
    async def create_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        user = interaction.user
        
        # Verifică dacă există deja un ticket
        for channel in guild.text_channels:
            if channel.name == f"🎫-{user.name.lower()}":
                await interaction.response.send_message(f"❌ Ai deja {channel.mention}!", ephemeral=True)
                return
        
        # Permisiuni canal
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
            guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)
        }
        
        # Caută sau creează categoria
        category = discord.utils.get(guild.categories, name="🎫 TICKETS")
        if not category:
            category = await guild.create_category("🎫 TICKETS")
        
        # Creează canalul ticket
        channel = await guild.create_text_channel(
            name=f"🎫-{user.name}",
            category=category,
            overwrites=overwrites,
            topic=f"Ticket creat de {user.name} | ID: {user.id}"
        )
        
        # Embed de bun venit în ticket
        embed = discord.Embed(
            title="🎫 Ticket Deschis",
            description=f"👤 **Creator:** {user.mention}\n"
                       f"📅 **Data:** {discord.utils.format_dt(datetime.now(), 'F')}\n\n"
                       f"**Descrie problema ta aici** și un membru staff îți va răspunde în curând.\n"
                       f"Apasă butonul de mai jos când problema este rezolvată.",
            color=0x2b2d31
        )
        embed.set_thumbnail(url=user.display_avatar.url)
        
        view = CloseTicketView()
        await channel.send(content=user.mention, embed=embed, view=view)
        await interaction.response.send_message(f"✅ Ticket creat: {channel.mention}", ephemeral=True)


class CloseTicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(label="🔒 Închide Ticket", style=discord.ButtonStyle.red, custom_id="close_ticket")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(
            title="⚠️ Confirmă Închiderea",
            description="Ești sigur că vrei să închizi acest ticket?",
            color=0xff0000
        )
        view = ConfirmCloseView()
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)


class ConfirmCloseView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=30)
    
    @discord.ui.button(label="✅ Da, închide", style=discord.ButtonStyle.green)
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        channel = interaction.channel
        cog = interaction.client.get_cog('Tickets')
        if cog:
            await cog.close_ticket_with_transcript(interaction, channel)
    
    @discord.ui.button(label="❌ Anulează", style=discord.ButtonStyle.grey)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.edit_message(content="✅ Acțiune anulată.", embed=None, view=None)


class Tickets(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.logs_channel_id = None
    
    @commands.Cog.listener()
    async def on_ready(self):
        self.bot.add_view(TicketView())
        self.bot.add_view(CloseTicketView())
        print("✅ Tickets cog încărcat!")
    
    @commands.hybrid_command(name="ticketsetup", description="Creează panoul de tickete + canal loguri")
    @commands.has_permissions(administrator=True)
    async def ticket_setup(self, ctx: commands.Context):
        """Creează sistemul complet de tickete"""
        guild = ctx.guild
        
        # 1. Creează canalul de loguri
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)
        }
        
        logs_channel = await guild.create_text_channel(
            name="📋-ticket-logs",
            overwrites=overwrites,
            topic="Transcripturi tickete în format HTML"
        )
        self.logs_channel_id = logs_channel.id
        
        # 2. Trimite panoul de tickete în canalul curent
        embed = discord.Embed(
            title="🎫 Sistem Tickete",
            description="**Ai nevoie de ajutor?**\n\n"
                       "Deschide un ticket apăsând butonul de mai jos.\n"
                       "Un membru din staff îți va răspunde în cel mai scurt timp.\n\n"
                       "📌 **Ce poți face într-un ticket:**\n"
                       "• Raportează o problemă\n"
                       "• Solicită suport tehnic\n"
                       "• Întrebări generale\n"
                       "• Raportează un utilizator",
            color=0x5865f2
        )
        embed.set_footer(text="Ticket-ul este privat între tine și staff")
        
        view = TicketView()
        await ctx.send(embed=embed, view=view)
        
        # 3. Confirmare
        await ctx.send(f"✅ **Setup complet!**\n📋 Canal loguri: {logs_channel.mention}\n🎫 Panou tickete: {ctx.channel.mention}", delete_after=10)
    
    @commands.hybrid_command(name="ticketpanel", description="Trimite panoul de tickete în canalul curent")
    @commands.has_permissions(administrator=True)
    async def ticket_panel(self, ctx: commands.Context):
        """Trimite doar panoul de tickete (fără să recreeze canalul de loguri)"""
        embed = discord.Embed(
            title="🎫 Sistem Tickete",
            description="**Ai nevoie de ajutor?**\n\n"
                       "Deschide un ticket apăsând butonul de mai jos.\n"
                       "Un membru din staff îți va răspunde în cel mai scurt timp.\n\n"
                       "📌 **Ce poți face într-un ticket:**\n"
                       "• Raportează o problemă\n"
                       "• Solicită suport tehnic\n"
                       "• Întrebări generale\n"
                       "• Raportează un utilizator",
            color=0x5865f2
        )
        embed.set_footer(text="Ticket-ul este privat între tine și staff")
        
        view = TicketView()
        await ctx.send(embed=embed, view=view)
        await ctx.send("✅ Panou creat!", delete_after=3)
    
    async def close_ticket_with_transcript(self, interaction: discord.Interaction, channel: discord.TextChannel):
        """Închide ticket-ul și generează transcriere HTML"""
        await interaction.response.edit_message(content="🔄 Se generează transcrierea...", embed=None, view=None)
        
        # Generează transcrierea HTML
        html_file = await self.generate_html_transcript(channel)
        
        # Găsește creatorul ticket-ului
        creator = None
        creator_name = channel.name.replace("🎫-", "")
        
        for member in interaction.guild.members:
            if member.name.lower() == creator_name.lower() or member.display_name.lower() == creator_name.lower():
                creator = member
                break
        
        if not creator and channel.topic:
            if "ID:" in channel.topic:
                try:
                    user_id = int(channel.topic.split("ID:")[1].strip())
                    creator = interaction.guild.get_member(user_id)
                except:
                    pass
        
        # Trimite în canalul de loguri
        if self.logs_channel_id:
            logs_channel = interaction.guild.get_channel(self.logs_channel_id)
            if logs_channel:
                embed = discord.Embed(
                    title="📋 Ticket Închis",
                    description=f"**Canal:** {channel.name}\n"
                               f"**Creator:** {creator.mention if creator else 'Necunoscut'}\n"
                               f"**Închis de:** {interaction.user.mention}\n"
                               f"**Data:** {discord.utils.format_dt(datetime.now(), 'F')}",
                    color=0xff0000
                )
                await logs_channel.send(embed=embed, file=discord.File(html_file))
        
        # Trimite în DM creatorului
        if creator:
            try:
                dm_embed = discord.Embed(
                    title="📋 Transcriere Ticket",
                    description=f"Ticket-ul tău de pe **{interaction.guild.name}** a fost închis.\n"
                               f"Găsești transcrierea conversației în fișierul HTML atașat.",
                    color=0x5865f2
                )
                dm_embed.add_field(name="📝 Canal", value=channel.name, inline=True)
                dm_embed.add_field(name="👤 Închis de", value=interaction.user.mention, inline=True)
                dm_embed.add_field(name="📅 Data", value=discord.utils.format_dt(datetime.now(), 'F'), inline=False)
                dm_embed.set_footer(text="Îți mulțumim că ai folosit sistemul de tickete!")
                
                await creator.send(embed=dm_embed, file=discord.File(html_file))
                print(f"✅ Transcriere HTML trimisă lui {creator.name}")
            except:
                print(f"❌ Nu s-a putut trimite DM lui {creator.name}")
        
        # Anunță și șterge canalul
        await channel.send("🔒 **Ticket închis.** Canalul va fi șters în 5 secunde...")
        await asyncio.sleep(5)
        await channel.delete()
        
        # Curăță fișierul temporar
        try:
            os.remove(html_file)
        except:
            pass
    
    async def generate_html_transcript(self, channel: discord.TextChannel) -> str:
        """Generează un fișier HTML cu transcrierea conversației"""
        messages = []
        async for msg in channel.history(limit=500, oldest_first=True):
            if not msg.author.bot or msg.embeds:
                messages.append(msg)
        
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Transcript - {channel.name}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Arial, sans-serif;
            background: #1e1f22;
            color: #dbdee1;
            padding: 20px;
            margin: 0;
        }}
        .header {{
            background: #2b2d31;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            border-left: 4px solid #5865f2;
        }}
        .header h1 {{
            margin: 0 0 10px 0;
            color: #fff;
        }}
        .header p {{
            margin: 5px 0;
            color: #b5bac1;
        }}
        .message {{
            background: #2b2d31;
            padding: 15px;
            margin-bottom: 10px;
            border-radius: 5px;
            display: flex;
        }}
        .avatar {{
            width: 40px;
            height: 40px;
            border-radius: 50%;
            margin-right: 15px;
        }}
        .content {{
            flex: 1;
        }}
        .author {{
            font-weight: bold;
            color: #fff;
            margin-bottom: 5px;
        }}
        .timestamp {{
            font-size: 12px;
            color: #949ba4;
            margin-left: 10px;
            font-weight: normal;
        }}
        .text {{
            color: #dbdee1;
            line-height: 1.5;
        }}
        .embed {{
            background: #1e1f22;
            padding: 10px;
            border-radius: 4px;
            margin-top: 10px;
            border-left: 4px solid #5865f2;
        }}
        .footer {{
            text-align: center;
            margin-top: 30px;
            padding: 20px;
            color: #949ba4;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🎫 Transcript Ticket: {channel.name}</h1>
        <p><strong>Server:</strong> {channel.guild.name}</p>
        <p><strong>Creat la:</strong> {channel.created_at.strftime('%d.%m.%Y %H:%M')}</p>
        <p><strong>Închis la:</strong> {datetime.now().strftime('%d.%m.%Y %H:%M')}</p>
        <p><strong>Mesaje totale:</strong> {len(messages)}</p>
    </div>
"""
        
        for msg in messages:
            timestamp = msg.created_at.strftime('%H:%M:%S')
            author_name = msg.author.display_name
            avatar_url = msg.author.display_avatar.url if msg.author.display_avatar else ""
            
            html_content += f"""
    <div class="message">
        <img class="avatar" src="{avatar_url}" alt="{author_name}">
        <div class="content">
            <div class="author">
                {author_name}
                <span class="timestamp">{timestamp}</span>
            </div>
            <div class="text">{msg.content or '<em>Conținut media/embed</em>'}</div>
"""
            
            for embed in msg.embeds:
                html_content += f"""
            <div class="embed">
                <strong>{embed.title or ''}</strong><br>
                {embed.description or ''}
            </div>
"""
            
            for attachment in msg.attachments:
                html_content += f"""
            <div class="embed">
                📎 <a href="{attachment.url}" style="color: #00a8fc;">{attachment.filename}</a>
            </div>
"""
            
            html_content += """
        </div>
    </div>
"""
        
        html_content += f"""
    <div class="footer">
        <p>Transcript generat automat • {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}</p>
    </div>
</body>
</html>
"""
        
        filename = f"transcript_{channel.name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return filename


async def setup(bot):
    await bot.add_cog(Tickets(bot))