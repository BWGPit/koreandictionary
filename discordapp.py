from interactions import *
from dotenv import load_dotenv
from os import getenv
import wrapper

load_dotenv()
TOKEN = getenv("TOKEN")

client = Client(token=TOKEN)

@listen()
async def on_ready():
    print("Ready")

@slash_command(
    name="search",
    description="Search a word on the Korean dictionary"
)
@integration_types(guild=True, user=True)
@slash_option(
    name="word",
    description="Search term",
    opt_type=OptionType.STRING,
    required=True
)
@slash_option(
    name="visible",
    description="Whether this message is visible to others",
    opt_type=OptionType.BOOLEAN,
    required=False
)
async def search(ctx: SlashContext, word: str, visible: bool = False):
    try:
        meanings = wrapper.getDetailedMeanings(word)
    except wrapper.ExpressionNotFoundError:
        return await ctx.send("No results found", ephemeral=not visible)
    embed = Embed(title=f"Meanings for {word}", color="#0a1e57")
    for m in meanings:
        embed.add_field(name=m[1] + " (" + m[2] + ")\n\n", value="\n".join(["**" + x[0] + "**" + ("" if len(x[1]) == 0 else "\n> _" + x[1].replace("\n", "_\n> _") + "_") for x in m[0]]))
    embed.set_footer(text="Stan QWER")
    await ctx.send(embed=embed, ephemeral=not visible)

client.start()