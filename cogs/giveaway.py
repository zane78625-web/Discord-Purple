import discord
from discord.ext import commands, tasks
import asyncio
import random
import json
import os
from datetime import datetime, timedelta
from typing import Optional

class GiveawayView(discord.ui.View):
    def __init__(self, end_time: datetime, winners: int, prize: str, host: discord.Member):
        super().__init__(timeout=None)
        self.end_time = end_time
        self.winners = winners
        self.prize = prize
        self.host = host
        self.entries = set()
        self.ended = False
    
    @discord.ui.button(label="🎉 Participă", style=discord.ButtonStyle.green, custom_id="giveaway_enter")
    async def enter_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.ended:
            await interaction.response.send_message("❌ Acest giveaway s-a terminat!", ephemeral=True)
            return
        
        if interaction.user.id in self.entries:
            self.entries.remove(interaction.user.id)
            await interaction.response.send_message("❌ Ai părăsit giveaway-ul! Poți reintra oricând.", ephemeral=True)
        else:
            self.entries.add(interaction.user.id)
            await interaction.response.send_message("✅ Ai intrat în giveaway! Mult noroc! 🍀", ephemeral=True)
        
        button.label = f"🎉 Participă ({len(self.entries)})"
        await interaction.message.edit(view=self)
    
    @discord.ui.button(label="📊 Status", style=discord.ButtonStyle.blurple, custom_id="giveaway_status")
    async def status_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        time_left = self.end_time - datetime.now()
        hours, remainder = divmod(time_left.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        
        embed = discord.Embed(
            title="📊 Status Giveaway",
            description=f"**Premiu:** {self.prize}\n"
                       f"**Participanți:** {len(self.entries)}\n"
                       f"**Câștigători:** {self.winners}\n"
                       f"**Timp rămas:** {hours}h {minutes}m {seconds}s\n"
                       f"**Organizator:** {self.host.mention}",
            color=0x5865f2
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @discord.ui.button(label="👥 Listă Participanți", style=discord.ButtonStyle.grey, custom_id="giveaway_list")
    async def list_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if len(self.entries) == 0:
            await interaction.response.send_message("📭 Niciun participant încă!", ephemeral=True)
            return
        
        participants_list = []
        for i, user_id in enumerate(list(self.entries)[:20], 1):
            user = interaction.guild.get_member(user_id)
            if user:
                participants_list.append(f"**{i}.** {user.mention}")
        
        text = "\n".join(participants_list)
        if len(self.entries) > 20:
            text += f"\n\n*...și încă {len(self.entries) - 20} participanți*"
        
        embed = discord.Embed(
            title=f"👥 Participanți ({len(self.entries)})",
            description=text,
            color=0x57f287
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

class Giveaway(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.active_giveaways = {}
        self.giveaway_check.start()
        self.load_giveaways()
    
    def cog_unload(self):
        self.giveaway_check.cancel()
    
    @tasks.loop(seconds=30)
    async def giveaway_check(self):
        """Verifică giveaway-urile active"""
        to_remove = []
        for msg_id, gw in list(self.active_giveaways.items()):
            if datetime.now() >= gw['end_time'] and not gw.get('ended', False):
                await self.end_giveaway(msg_id)
                to_remove.append(msg_id)
        
        for msg_id in to_remove:
            if msg_id in self.active_giveaways:
                del self.active_giveaways[msg_id]
                self.save_giveaways()
    
    @giveaway_check.before_loop
    async def before_giveaway_check(self):
        await self.bot.wait_until_ready()
    
    def load_giveaways(self):
        """Încarcă giveaway-urile din fișier"""
        if os.path.exists('giveaways.json'):
            try:
                with open('giveaways.json', 'r') as f:
                    data = json.load(f)
                    for msg_id, gw_data in data.items():
                        if 'end_time' in gw_data:
                            gw_data['end_time'] = datetime.fromisoformat(gw_data['end_time'])
                            gw_data['ended'] = True
                            if 'view' in gw_data:
                                del gw_data['view']
                            self.active_giveaways[int(msg_id)] = gw_data
            except Exception as e:
                print(f"Eroare la încărcarea giveaway-urilor: {e}")
    
    def save_giveaways(self):
        """Salvează giveaway-urile în fișier"""
        data = {}
        for msg_id, gw in self.active_giveaways.items():
            if 'end_time' in gw and isinstance(gw['end_time'], datetime):
                data[str(msg_id)] = {
                    'channel_id': gw['channel_id'],
                    'prize': gw['prize'],
                    'winners': gw['winners'],
                    'end_time': gw['end_time'].isoformat(),
                    'host_id': gw.get('host_id', 0),
                    'required_role': gw.get('required_role'),
                    'ended': gw.get('ended', False)
                }
        with open('giveaways.json', 'w') as f:
            json.dump(data, f, indent=2)
    
    @commands.hybrid_command(name="gstart", description="🎉 Pornește un giveaway nou")
    @commands.has_permissions(manage_guild=True)
    async def gstart(self, ctx: commands.Context, timp: str, castigatori: int, cerinte: Optional[str] = None, *, premiu: str):
        """
        Creează un giveaway avansat
        
        **Parametri:**
        `timp` - Durata (ex: 10m, 2h, 1d)
        `castigatori` - Număr câștigători
        `cerinte` - Opțional: niciun rol / rol specific
        `premiu` - Denumirea premiului
        
        **Exemple:**
        `!gstart 1h 1 Nitro Classic`
        `!gstart 30m 2 @Member 1000 credite`
        """
        
        seconds = self.parse_time(timp)
        if seconds == 0:
            await ctx.send("❌ Format timp invalid! Folosește: 10s, 5m, 2h, 1d")
            return
        
        if castigatori < 1 or castigatori > 20:
            await ctx.send("❌ Numărul de câștigători trebuie să fie între 1 și 20!")
            return
        
        end_time = datetime.now() + timedelta(seconds=seconds)
        
        required_role = None
        if cerinte:
            if cerinte.startswith('<@&') and cerinte.endswith('>'):
                try:
                    role_id = int(cerinte[3:-1])
                    required_role = ctx.guild.get_role(role_id)
                except:
                    pass
        
        embed = discord.Embed(
            title=f"🎉 **GIVEAWAY**",
            description=f"### {premiu}\n\n"
                       f"🏆 **Premiu:** {premiu}\n"
                       f"👑 **Organizator:** {ctx.author.mention}\n"
                       f"👥 **Câștigători:** {castigatori}\n"
                       f"{f'🔒 **Cerință:** {required_role.mention}' if required_role else ''}\n"
                       f"⏰ **Se termină:** {discord.utils.format_dt(end_time, 'R')}\n\n"
                       f"**Apasă butonul 🎉 pentru a participa!**",
            color=0x9b59b6
        )
        embed.set_thumbnail(url="https://cdn.discordapp.com/emojis/855405748074446868.png")
        embed.set_footer(text=f"ID: {ctx.author.id} • Apasă butoanele pentru mai multe opțiuni")
        
        view = GiveawayView(end_time, castigatori, premiu, ctx.author)
        msg = await ctx.send(content="🎉 **GIVEAWAY ACTIV** 🎉", embed=embed, view=view)
        
        self.active_giveaways[msg.id] = {
            'view': view,
            'channel_id': ctx.channel.id,
            'message_id': msg.id,
            'prize': premiu,
            'winners': castigatori,
            'end_time': end_time,
            'host_id': ctx.author.id,
            'required_role': required_role.id if required_role else None,
            'ended': False
        }
        
        self.save_giveaways()
        await ctx.send("✅ Giveaway creat cu succes!", delete_after=3)
    
    @commands.hybrid_command(name="gend", description="⏹️ Termină un giveaway manual")
    @commands.has_permissions(manage_guild=True)
    async def gend(self, ctx: commands.Context, message_id: str):
        """Termină un giveaway folosind ID-ul mesajului"""
        try:
            msg_id = int(message_id)
        except:
            await ctx.send("❌ ID mesaj invalid!")
            return
        
        if msg_id in self.active_giveaways:
            await self.end_giveaway(msg_id)
            await ctx.send("✅ Giveaway terminat manual!")
        else:
            await ctx.send("❌ Nu am găsit niciun giveaway cu acest ID!")
    
    @commands.hybrid_command(name="greroll", description="🔄 Realegere câștigători")
    @commands.has_permissions(manage_guild=True)
    async def greroll(self, ctx: commands.Context, message_id: str):
        """Realegere câștigători pentru un giveaway terminat"""
        try:
            msg_id = int(message_id)
        except:
            await ctx.send("❌ ID mesaj invalid!")
            return
        
        try:
            msg = await ctx.channel.fetch_message(msg_id)
        except:
            await ctx.send("❌ Nu am găsit mesajul giveaway-ului!")
            return
        
        for embed in msg.embeds:
            if "GIVEAWAY" in embed.title:
                description = embed.description
                if "Premiu:" in description:
                    prize = description.split("Premiu:")[1].split("\n")[0].strip()
                    
                    reaction = discord.utils.get(msg.reactions, emoji="🎉")
                    if reaction:
                        users = [user async for user in reaction.users() if not user.bot]
                        if users:
                            winners = random.sample(users, min(1, len(users)))
                            winners_mentions = ", ".join(w.mention for w in winners)
                            
                            reroll_embed = discord.Embed(
                                title="🔄 **REROLL GIVEAWAY**",
                                description=f"**Noi câștigători pentru:** {prize}\n"
                                           f"**Câștigători:** {winners_mentions}",
                                color=0xf1c40f
                            )
                            await ctx.send(embed=reroll_embed)
                            await ctx.send(f"🎉 Felicitări {winners_mentions}! Ați câștigat **{prize}**!")
                            return
        
        await ctx.send("❌ Nu am putut realega câștigătorii!")
    
    @commands.hybrid_command(name="glist", description="📋 Listă giveaway-uri active")
    @commands.has_permissions(manage_guild=True)
    async def glist(self, ctx: commands.Context):
        """Afișează toate giveaway-urile active"""
        if not self.active_giveaways:
            await ctx.send("📭 Nu există giveaway-uri active momentan!")
            return
        
        embed = discord.Embed(
            title="🎉 Giveaway-uri Active",
            color=0x9b59b6
        )
        
        for msg_id, gw in self.active_giveaways.items():
            channel = self.bot.get_channel(gw['channel_id'])
            time_left = gw['end_time'] - datetime.now()
            
            if time_left.total_seconds() > 0:
                hours, remainder = divmod(time_left.seconds, 3600)
                minutes, seconds = divmod(remainder, 60)
                time_str = f"{hours}h {minutes}m {seconds}s"
            else:
                time_str = "Se termină..."
            
            entries_count = len(gw.get('view', {}).entries) if 'view' in gw else 0
            
            embed.add_field(
                name=f"ID: {msg_id}",
                value=f"**Premiu:** {gw['prize']}\n"
                      f"**Canal:** {channel.mention if channel else 'N/A'}\n"
                      f"**Participanți:** {entries_count}\n"
                      f"**Timp rămas:** {time_str}",
                inline=False
            )
        
        await ctx.send(embed=embed)
    
    def parse_time(self, time_str: str) -> int:
        """Convertește string timp în secunde"""
        try:
            if time_str.endswith('s'):
                return int(time_str[:-1])
            elif time_str.endswith('m'):
                return int(time_str[:-1]) * 60
            elif time_str.endswith('h'):
                return int(time_str[:-1]) * 3600
            elif time_str.endswith('d'):
                return int(time_str[:-1]) * 86400
            elif time_str.endswith('w'):
                return int(time_str[:-1]) * 604800
        except:
            return 0
        return 0
    
    async def end_giveaway(self, message_id: int):
        """Termină un giveaway și alege câștigătorii"""
        if message_id not in self.active_giveaways:
            return
        
        gw = self.active_giveaways[message_id]
        
        if gw.get('ended', False):
            return
        
        gw['ended'] = True
        
        view = gw.get('view')
        if not view:
            return
        
        view.ended = True
        entries = list(view.entries) if view else []
        
        channel = self.bot.get_channel(gw['channel_id'])
        if not channel:
            return
        
        try:
            msg = await channel.fetch_message(message_id)
        except:
            return
        
        if gw.get('required_role'):
            role = channel.guild.get_role(gw['required_role'])
            if role:
                valid_entries = []
                for user_id in entries:
                    member = channel.guild.get_member(user_id)
                    if member and role in member.roles:
                        valid_entries.append(user_id)
                entries = valid_entries
        
        winners_list = []
        if len(entries) > 0:
            winners_list = random.sample(entries, min(gw['winners'], len(entries)))
        
        if winners_list:
            winners_mentions = []
            for user_id in winners_list:
                user = channel.guild.get_member(user_id)
                if user:
                    winners_mentions.append(user.mention)
            winners_text = ", ".join(winners_mentions)
        else:
            winners_text = "Niciun câștigător valid 😢"
        
        embed = discord.Embed(
            title="🎉 **GIVEAWAY TERMINAT**",
            description=f"### {gw['prize']}\n\n"
                       f"🏆 **Premiu:** {gw['prize']}\n"
                       f"👥 **Participanți totali:** {len(entries)}\n"
                       f"🏅 **Câștigători:** {winners_text}\n\n"
                       f"*Giveaway organizat de <@{gw['host_id']}>*",
            color=0xff0000
        )
        embed.set_thumbnail(url="https://cdn.discordapp.com/emojis/855405748074446868.png")
        
        for item in view.children:
            item.disabled = True
        
        await msg.edit(content="🎉 **GIVEAWAY TERMINAT** 🎉", embed=embed, view=view)
        
        if winners_list:
            winners_mentions = [f"<@{uid}>" for uid in winners_list]
            await channel.send(
                f"🎉 **Felicitări** {', '.join(winners_mentions)}!\n"
                f"Ați câștigat **{gw['prize']}**!\n"
                f"Contactați <@{gw['host_id']}> pentru a revendica premiul!"
            )
        
        self.save_giveaways()

async def setup(bot):
    await bot.add_cog(Giveaway(bot))