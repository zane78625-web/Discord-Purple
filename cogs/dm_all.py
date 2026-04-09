import discord
from discord.ext import commands
import asyncio

class DMAll(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.dm_tasks = {}
    
    @commands.hybrid_command(name="dmall", description="📨 Trimite mesaj privat tuturor membrilor")
    @commands.has_permissions(administrator=True)
    async def dmall(self, ctx: commands.Context, *, mesaj: str):
        """
        Trimite un mesaj privat tuturor membrilor serverului
        
        **Exemplu:**
        `!dmall Salutare tuturor! Avem un nou eveniment pe server!`
        """
        
        if len(mesaj) > 2000:
            await ctx.send("❌ Mesajul este prea lung! Maxim 2000 caractere.")
            return
        
        # Confirmare
        embed = discord.Embed(
            title="📨 Confirmare DM All",
            description=f"**Mesaj:**\n{mesaj}\n\n"
                       f"**Server:** {ctx.guild.name}\n"
                       f"**Membri totali:** {len(ctx.guild.members)}\n\n"
                       f"⚠️ **Atenție!** Acest proces poate dura câteva minute.\n"
                       f"Unii membri pot avea DM-urile închise.",
            color=0xf1c40f
        )
        
        view = ConfirmDMView(ctx.author, mesaj, ctx.guild)
        await ctx.send(embed=embed, view=view)
    
    async def send_dm_all(self, interaction: discord.Interaction, mesaj: str, guild: discord.Guild):
        """Procesul efectiv de trimitere DM"""
        members = [m for m in guild.members if not m.bot]
        total = len(members)
        success = 0
        failed = 0
        
        # Creează embed de progres
        progress_embed = discord.Embed(
            title="📨 Trimitere DM All în progres...",
            description=f"**Mesaj:** {mesaj[:100]}{'...' if len(mesaj) > 100 else ''}\n\n"
                       f"**Progres:** 0/{total} (0%)\n"
                       f"**✅ Succes:** 0\n"
                       f"**❌ Eșec:** 0",
            color=0x3498db
        )
        
        # Trimite mesajul de progres în canal
        progress_msg = await interaction.channel.send(embed=progress_embed)
        
        # Procesează fiecare membru
        for i, member in enumerate(members):
            try:
                # Creează embed personalizat pentru fiecare membru
                dm_embed = discord.Embed(
                    title=f"📨 Mesaj de la {guild.name}",
                    description=mesaj,
                    color=0x5865f2,
                    timestamp=discord.utils.utcnow()
                )
                dm_embed.set_footer(
                    text=f"Trimis de {interaction.user.name} • Poți bloca DM-urile din setări",
                    icon_url=interaction.user.display_avatar.url
                )
                
                # Trimite DM
                await member.send(embed=dm_embed)
                success += 1
                
                # Pauză pentru a evita rate limit
                await asyncio.sleep(0.5)
                
            except discord.Forbidden:
                # Utilizatorul are DM-urile închise
                failed += 1
            except Exception as e:
                # Alte erori
                failed += 1
                print(f"Eroare la trimiterea DM către {member.name}: {e}")
            
            # Actualizează progresul la fiecare 5 membri sau la final
            if (i + 1) % 5 == 0 or i == total - 1:
                percentage = ((i + 1) / total) * 100
                
                # Creează bara de progres vizuală
                bar_length = 20
                filled = int(bar_length * (i + 1) / total)
                bar = '█' * filled + '░' * (bar_length - filled)
                
                progress_embed.description = (
                    f"**Mesaj:** {mesaj[:100]}{'...' if len(mesaj) > 100 else ''}\n\n"
                    f"**Progres:** [{bar}] {percentage:.1f}%\n"
                    f"**Membri procesați:** {i+1}/{total}\n"
                    f"**✅ Succes:** {success}\n"
                    f"**❌ Eșec:** {failed}"
                )
                
                await progress_msg.edit(embed=progress_embed)
        
        # Mesaj final
        if success > 0:
            color = 0x57f287  # Verde
            status = "✅ SUCCES"
        elif failed == total:
            color = 0xff0000  # Roșu
            status = "❌ EȘEC TOTAL"
        else:
            color = 0xf1c40f  # Galben
            status = "⚠️ PARȚIAL"
        
        final_embed = discord.Embed(
            title=f"📨 DM All Complet - {status}",
            description=f"**Rezultate finale:**\n\n"
                       f"✅ **Trimise cu succes:** {success}\n"
                       f"❌ **Eșuate (DM închise):** {failed}\n"
                       f"📊 **Total membri:** {total}\n"
                       f"📈 **Rată succes:** {(success/total*100):.1f}%",
            color=color,
            timestamp=discord.utils.utcnow()
        )
        
        final_embed.set_footer(
            text=f"Executat de {interaction.user.name}",
            icon_url=interaction.user.display_avatar.url
        )
        
        await progress_msg.edit(embed=final_embed)


class ConfirmDMView(discord.ui.View):
    def __init__(self, author, mesaj, guild):
        super().__init__(timeout=30)
        self.author = author
        self.mesaj = mesaj
        self.guild = guild
    
    @discord.ui.button(label="✅ Confirmă", style=discord.ButtonStyle.green)
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        # Verifică dacă utilizatorul care apasă este cel care a inițiat comanda
        if interaction.user != self.author:
            await interaction.response.send_message(
                "❌ Doar cel care a inițiat comanda poate confirma!", 
                ephemeral=True
            )
            return
        
        # Dezactivează butoanele
        for item in self.children:
            item.disabled = True
        
        # Editează mesajul original
        await interaction.response.edit_message(
            content="🔄 **Se trimit mesajele...** Acest proces poate dura câteva minute.",
            embed=None,
            view=self
        )
        
        # Pornește procesul de trimitere
        cog = interaction.client.get_cog('DMAll')
        if cog:
            await cog.send_dm_all(interaction, self.mesaj, self.guild)
    
    @discord.ui.button(label="❌ Anulează", style=discord.ButtonStyle.red)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        # Verifică dacă utilizatorul care apasă este cel care a inițiat comanda
        if interaction.user != self.author:
            await interaction.response.send_message(
                "❌ Doar cel care a inițiat comanda poate anula!", 
                ephemeral=True
            )
            return
        
        # Dezactivează butoanele
        for item in self.children:
            item.disabled = True
        
        # Editează mesajul
        embed = discord.Embed(
            title="❌ DM All Anulat",
            description="Acțiunea a fost anulată de utilizator.",
            color=0xff0000
        )
        
        await interaction.response.edit_message(embed=embed, view=self)
    
    async def on_timeout(self):
        """Se execută când view-ul expiră (30 secunde)"""
        # Dezactivează butoanele
        for item in self.children:
            item.disabled = True
        
        # Găsește mesajul și editează-l
        if hasattr(self, 'message'):
            embed = discord.Embed(
                title="⏰ Timp Expirat",
                description="Confirmarea a expirat. Folosește din nou comanda `!dmall`.",
                color=0x95a5a6
            )
            await self.message.edit(embed=embed, view=self)


async def setup(bot):
    await bot.add_cog(DMAll(bot))