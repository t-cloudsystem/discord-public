from datetime import timedelta
import os
from logging import getLogger, StreamHandler, DEBUG, INFO

from discord import Embed
import discord
from discord.ext import commands

logger = getLogger(__name__)
handler = StreamHandler()
handler.setLevel(DEBUG)
logger.setLevel(INFO)
logger.addHandler(handler)
logger.propagate = False

result_title = [
    ("ファイト！", 3.0, discord.Color.green()),
    ("あと一歩！", 2.0, discord.Color.green()),
    ("いいね！", 1.0, discord.Color.blue()),
    ("上手い！", 0.5, discord.Color.blue()),
    ("プロ", 0.3, discord.Color.gold()),
    ("名人", 0.2, discord.Color.gold()),
    ("達人", 0.1, discord.Color.gold()),
    ("超人", 0.05, discord.Color.purple()),
    ("神", 0.01, discord.Color.purple()),
    ("伝説", 0.0, discord.Color.dark_red()),
]


def get_brief_practice_result(message: discord.Message) -> discord.Embed:
    """メッセージから簡易的な練習結果を取得する"""
    embed = Embed(title="結果")

    error_second = message.created_at.second + message.created_at.microsecond / 1_000_000
    if error_second >= 30:
        embed.description = f"❌フライング (誤差: {error_second - 60:.2f}秒)"
        embed.color = discord.Color.red()

    else:
        for title, threshold, color in result_title:
            if error_second >= threshold:
                embed.description = f"{title} (誤差: {error_second:.2f}秒)"
                embed.color = color
                break

    return embed


def get_practice_result(message: discord.Message) -> discord.Embed:
    """メッセージから練習結果を取得する"""
    if message.author.bot:
        return Embed(title="あけおめRTA練習結果", description="Botによる送信は無効です。", color=discord.Color.red())

    embed = Embed(title="あけおめRTA練習結果")
    embed.add_field(
        name="送信日時",
        value=f"{(message.created_at + timedelta(hours=9)).strftime('%Y-%m-%d %H:%M:%S.%f')[:-4]} (JST)",
        inline=False,
    )

    error_second = message.created_at.second + message.created_at.microsecond / 1_000_000
    if error_second >= 30:
        embed.add_field(
            name="結果",
            value=f"❌フライング (誤差: {error_second - 60:.2f}秒)",
            inline=False,
        )
        embed.color = discord.Color.red()

    else:
        for title, threshold, color in result_title:
            if error_second >= threshold:
                embed.add_field(name="結果", value=f"{title} (誤差: {error_second:.2f}秒)", inline=False)
                embed.color = color
                break

    if message.content != "あけおめ":
        embed.add_field(name="注意", value="※本番は、「あけおめ」以外のメッセージは無効です！", inline=False)

    return embed


async def show_time(interaction: discord.Interaction, message: discord.Message):
    await interaction.response.send_message(
        embed=get_practice_result(message),
        ephemeral=message.channel.id != int(os.environ.get("DISCORD_NEW_YEARS_RTA_CHANNELID")),
    )


class NewYearsRTACog(commands.Cog):
    """あけおめRTA練習用のCog"""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.tree = bot.tree
        self.context_menu = discord.app_commands.ContextMenu(
            name="あけおめRTA練習",
            callback=show_time,
        )
        self.bot.tree.add_command(self.context_menu)

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author == self.bot.user:
            return

        if (
            message.channel.id == int(os.environ.get("DISCORD_NEW_YEARS_RTA_CHANNELID"))
            and min(message.created_at.second, 60 - message.created_at.second) <= 5
        ):
            await message.reply(embed=get_brief_practice_result(message))


async def setup(bot: commands.Bot):
    """Cogのセットアップ関数"""
    await bot.add_cog(NewYearsRTACog(bot))
    logger.info("NewYearsRTACog セットアップ完了")
