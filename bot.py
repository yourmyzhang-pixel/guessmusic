import discord
from discord.ext import commands
from discord.ui import Button, View, Modal, TextInput
import os

TOKEN = os.environ.get('TOKEN') # ดึง Token จากหน้าเว็บ Render โดยตรง ปลอดภัยที่สุด
bot = commands.Bot(command_prefix="!", intents=discord.Intents.default())
bot.intents.message_content = True

# เก็บข้อมูลรายเซิร์ฟเวอร์ไว้ในหน่วยความจำ
server_data = {}

def get_data(guild_id):
    if guild_id not in server_data:
        server_data[guild_id] = {"song": "", "artist": "", "max_winners": 50, "winners": 0, "req_channel": None}
    return server_data[guild_id]

class RequestModal(Modal, title='💌 스페셜 리퀘스트'):
    req = TextInput(label='คำขอของคุณ', style=discord.TextStyle.paragraph)
    async def on_submit(self, interaction: discord.Interaction):
        data = get_data(interaction.guild_id)
        channel = bot.get_channel(data["req_channel"])
        if channel:
            embed = discord.Embed(title="💌 คำขอใหม่!", description=self.req.value, color=0xbde0cc)
            embed.set_author(name=interaction.user.name, icon_url=interaction.user.avatar.url)
            await channel.send(embed=embed)
            await interaction.response.send_message("✅ ส่งคำขอเรียบร้อย!", ephemeral=True)
        else:
            await interaction.response.send_message("❌ แอดมินยังไม่ได้ตั้งห้องรับคำขอ (!setchannel)", ephemeral=True)

class GuessModal(Modal, title='☁️ 정답 제출'):
    ans = TextInput(label='คำตอบ')
    async def on_submit(self, interaction: discord.Interaction):
        data = get_data(interaction.guild_id)
        if data["winners"] >= data["max_winners"]:
            await interaction.response.send_message("⏳ เต็มแล้วจ้า", ephemeral=True)
            return
        if self.ans.value.strip().lower() == data["song"].lower():
            data["winners"] += 1
            await interaction.response.send_message("🎉 ถูกต้อง! กดปุ่มนี้เพื่อส่งคำขอ", view=View().add_item(Button(label="💌 ส่งคำขอ", style=discord.ButtonStyle.success, custom_id="req_btn")), ephemeral=True)
        else:
            await interaction.response.send_message("❌ ผิดนะ ลองใหม่!", ephemeral=True)

@bot.event
async def on_interaction(interaction):
    if interaction.type == discord.InteractionType.component:
        if interaction.data["custom_id"] == "req_btn":
            await interaction.response.send_modal(RequestModal())
        elif interaction.data["custom_id"] == "guess_btn":
            await interaction.response.send_modal(GuessModal())

@bot.command()
@commands.has_permissions(administrator=True)
async def setchannel(ctx):
    get_data(ctx.guild.id)["req_channel"] = ctx.channel.id
    await ctx.send("✅ ตั้งห้องรับคำขอเรียบร้อย!")

@bot.command()
@commands.has_permissions(administrator=True)
async def setans(ctx, song: str):
    data = get_data(ctx.guild.id)
    data["song"] = song
    data["winners"] = 0
    await ctx.send(f"✅ ตั้งคำตอบเป็น: {song}")

@bot.command()
@commands.has_permissions(administrator=True)
async def panel(ctx):
    view = View(timeout=None)
    view.add_item(Button(label="💭 กดทายคำตอบ", style=discord.ButtonStyle.secondary, custom_id="guess_btn"))
    embed = discord.Embed(title="✧ ˚. exclusive guess content !", description="อัปโหลดรูปภาพแล้วพิมพ์ !panel", color=0xbde0cc)
    if ctx.message.attachments: embed.set_image(url=ctx.message.attachments[0].url)
    await ctx.send(embed=embed, view=view)

bot.run(TOKEN)