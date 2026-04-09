import discord
from discord.ext import commands
import json
import os

class AutoRole(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.autorole_data = {}
        self.load_data()
    
    def load_data(self):
        """Încarcă datele din fișier"""
        if os.path.exists('autorole.json'):
            try:
                with open('autorole.json', 'r') as f:
                    data = json.load(f)
                    # Convertește cheile în string pentru consistență
                    self.autorole_data = {str(k): v for k, v in data.items()}
            except:
                self.autorole_data = {}
    
    def save_data(self):
        """Salvează datele în fișier"""
        with open('autorole.json', 'w') as f:
            json.dump(self.autorole_data, f, indent=2)
    
    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        """Adaugă automat rolul când un membru se alătură"""
        guild_id = str(member.guild.id)
        
        if guild_id in self.autorole_data:
            role_id = self.autorole_data[guild_id].get('role_id')
            enabled = self.autorole_data[guild_id].get('enabled', True)
            
            if enabled and role_id:
                role = member.guild.get_role(role_id)
                if role:
                    try:
                        # Verifică dacă botul are permisiunea să adauge rolul
                        if member.guild.me.top_role > role:
                            await member.add_roles(role, reason="Auto-role la join")
                            print(f"✅ Auto-role: {role.name} adăugat lui {member.name}")
                        else:
                            print(f"❌ Auto-role: Nu am permisiunea să adaug rolul {role.name}")
                    except discord.Forbidden:
                        print(f"❌ Auto-role: Permisiune insuficientă pentru {member.name}")
                    except Exception as e:
                        print(f"❌ Auto-role: Eroare la adăugarea rolului - {e}")
                else:
                    print(f"❌ Auto-role: Rolul cu ID {role_id} nu mai există!")
    
    @commands.hybrid_group(name="autorole", description="⚙️ Setări Auto Role")
    @commands.has_permissions(manage_roles=True)
    async def autorole(self, ctx: commands.Context):
        if ctx.invoked_subcommand is None:
            embed = discord.Embed(
                title="⚙️ Auto Role System",
                color=0x3498db
            )
            
            guild_id = str(ctx.guild.id)
            if guild_id in self.autorole_data:
                role_id = self.autorole_data[guild_id].get('role_id')
                enabled = self.autorole_data[guild_id].get('enabled', True)
                role = ctx.guild.get_role(role_id) if role_id else None
                
                status = "✅ Activ" if enabled and role else "❌ Inactiv"
                if enabled and not role:
                    status = "⚠️ Rol șters - Reactivați!"
                
                embed.add_field(
                    name="📋 Configurare curentă",
                    value=f"**Rol:** {role.mention if role else '❌ Nesetat'}\n"
                          f"**Status:** {status}\n"
                          f"**Membri cu acest rol:** {len(role.members) if role else 0}",
                    inline=False
                )
            else:
                embed.add_field(
                    name="📋 Status",
                    value="❌ Auto-role nu este configurat pe acest server!",
                    inline=False
                )
            
            embed.add_field(
                name="📝 Comenzi disponibile",
                value="`!autorole set @rol` - Setează rolul auto\n"
                      "`!autorole remove` - Dezactivează auto-role\n"
                      "`!autorole enable` - Activează auto-role\n"
                      "`!autorole disable` - Dezactivează temporar\n"
                      "`!autorole status` - Vezi configurarea\n"
                      "`!autorole test` - Testează cu tine",
                inline=False
            )
            
            await ctx.send(embed=embed)
    
    @autorole.command(name="set", description="Setează rolul pentru auto-role")
    async def autorole_set(self, ctx: commands.Context, role: discord.Role):
        """Setează rolul care va fi adăugat automat"""
        # Verifică dacă botul poate acorda acest rol
        if ctx.guild.me.top_role <= role:
            embed = discord.Embed(
                title="❌ Eroare",
                description=f"Nu pot acorda rolul {role.mention} deoarece este mai sus decât rolul meu!",
                color=0xff0000
            )
            await ctx.send(embed=embed)
            return
        
        guild_id = str(ctx.guild.id)
        
        if guild_id not in self.autorole_data:
            self.autorole_data[guild_id] = {}
        
        self.autorole_data[guild_id]['role_id'] = role.id
        self.autorole_data[guild_id]['enabled'] = True
        self.save_data()
        
        embed = discord.Embed(
            title="✅ Auto Role Setat",
            description=f"Rolul {role.mention} va fi adăugat automat membrilor noi!",
            color=0x57f287
        )
        embed.add_field(name="🎭 Rol", value=role.mention, inline=True)
        embed.add_field(name="🎨 Culoare", value=str(role.color), inline=True)
        embed.add_field(name="📊 Poziție", value=f"{role.position}/{len(ctx.guild.roles)}", inline=True)
        embed.set_footer(text="Folosește !autorole test pentru a verifica")
        
        await ctx.send(embed=embed)
    
    @autorole.command(name="remove", description="Dezactivează și șterge auto-role")
    async def autorole_remove(self, ctx: commands.Context):
        guild_id = str(ctx.guild.id)
        
        if guild_id in self.autorole_data:
            del self.autorole_data[guild_id]
            self.save_data()
            embed = discord.Embed(
                title="✅ Auto Role Dezactivat",
                description="Configurarea auto-role a fost ștearsă!",
                color=0xff0000
            )
        else:
            embed = discord.Embed(
                title="❌ Eroare",
                description="Auto-role nu este configurat pe acest server!",
                color=0xff0000
            )
        
        await ctx.send(embed=embed)
    
    @autorole.command(name="enable", description="Activează auto-role")
    async def autorole_enable(self, ctx: commands.Context):
        guild_id = str(ctx.guild.id)
        
        if guild_id not in self.autorole_data:
            embed = discord.Embed(
                title="❌ Eroare",
                description="Configurează mai întâi un rol cu `!autorole set @rol`!",
                color=0xff0000
            )
            await ctx.send(embed=embed)
            return
        
        self.autorole_data[guild_id]['enabled'] = True
        self.save_data()
        
        role_id = self.autorole_data[guild_id].get('role_id')
        role = ctx.guild.get_role(role_id) if role_id else None
        
        embed = discord.Embed(
            title="✅ Auto Role Activat",
            description=f"Rolul {role.mention if role else 'configurat'} va fi adăugat membrilor noi!",
            color=0x57f287
        )
        await ctx.send(embed=embed)
    
    @autorole.command(name="disable", description="Dezactivează temporar auto-role")
    async def autorole_disable(self, ctx: commands.Context):
        guild_id = str(ctx.guild.id)
        
        if guild_id not in self.autorole_data:
            embed = discord.Embed(
                title="❌ Eroare",
                description="Auto-role nu este configurat pe acest server!",
                color=0xff0000
            )
            await ctx.send(embed=embed)
            return
        
        self.autorole_data[guild_id]['enabled'] = False
        self.save_data()
        
        embed = discord.Embed(
            title="⏸️ Auto Role Dezactivat Temporar",
            description="Niciun rol nu va fi adăugat automat până la reactivare.",
            color=0xf1c40f
        )
        await ctx.send(embed=embed)
    
    @autorole.command(name="status", description="Verifică statusul auto-role")
    async def autorole_status(self, ctx: commands.Context):
        guild_id = str(ctx.guild.id)
        
        if guild_id in self.autorole_data:
            role_id = self.autorole_data[guild_id].get('role_id')
            enabled = self.autorole_data[guild_id].get('enabled', True)
            role = ctx.guild.get_role(role_id) if role_id else None
            
            embed = discord.Embed(
                title="📊 Auto Role Status",
                color=0x3498db if enabled and role else 0xf1c40f
            )
            
            embed.add_field(
                name="🎭 Rol configurat",
                value=role.mention if role else "❌ Rol șters",
                inline=True
            )
            embed.add_field(
                name="📊 Status",
                value="✅ Activ" if enabled and role else "⏸️ Dezactivat" if not enabled else "⚠️ Rol invalid",
                inline=True
            )
            embed.add_field(
                name="👥 Membri cu rolul",
                value=str(len(role.members)) if role else "0",
                inline=True
            )
            
            # Verifică permisiunile botului
            if role:
                if ctx.guild.me.top_role > role:
                    embed.add_field(
                        name="✅ Permisiuni bot",
                        value="Botul poate acorda acest rol",
                        inline=False
                    )
                else:
                    embed.add_field(
                        name="⚠️ Permisiuni bot",
                        value="Botul NU poate acorda acest rol! Mută rolul botului mai sus!",
                        inline=False
                    )
        else:
            embed = discord.Embed(
                title="❌ Auto Role Inactiv",
                description="Nu există nicio configurare pentru auto-role!\n"
                           "Folosește `!autorole set @rol` pentru a configura.",
                color=0xff0000
            )
        
        await ctx.send(embed=embed)
    
    @autorole.command(name="test", description="Testează auto-role pe tine însuți")
    @commands.has_permissions(manage_roles=True)
    async def autorole_test(self, ctx: commands.Context):
        """Simulează un join și adaugă rolul configurat"""
        guild_id = str(ctx.guild.id)
        
        if guild_id not in self.autorole_data:
            await ctx.send("❌ Auto-role nu este configurat!")
            return
        
        role_id = self.autorole_data[guild_id].get('role_id')
        enabled = self.autorole_data[guild_id].get('enabled', True)
        
        if not enabled:
            await ctx.send("❌ Auto-role este dezactivat momentan!")
            return
        
        if not role_id:
            await ctx.send("❌ Niciun rol configurat!")
            return
        
        role = ctx.guild.get_role(role_id)
        if not role:
            await ctx.send("❌ Rolul configurat nu mai există!")
            return
        
        # Încearcă să adauge rolul
        try:
            if role in ctx.author.roles:
                await ctx.author.remove_roles(role, reason="Test auto-role - remove")
                await ctx.send(f"✅ Rolul {role.mention} a fost **șters** pentru test. Adaugă-l din nou cu `!autorole test`")
            else:
                await ctx.author.add_roles(role, reason="Test auto-role")
                
                embed = discord.Embed(
                    title="✅ Test Auto Role Reușit",
                    description=f"Rolul {role.mention} a fost adăugat cu succes!",
                    color=0x57f287
                )
                await ctx.send(embed=embed)
        except discord.Forbidden:
            embed = discord.Embed(
                title="❌ Eroare Permisiuni",
                description="Nu am permisiunea să adaug acest rol!\n"
                           "Asigură-te că rolul botului este **mai sus** decât rolul de auto-role.",
                color=0xff0000
            )
            await ctx.send(embed=embed)
        except Exception as e:
            await ctx.send(f"❌ Eroare: {e}")


async def setup(bot):
    await bot.add_cog(AutoRole(bot))