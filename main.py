import contextlib
import os

import discohook
from dotenv import load_dotenv
from starlette.responses import FileResponse
from challenge import generate_captcha

load_dotenv()


@contextlib.asynccontextmanager
async def lifespan(client: discohook.Client):
    try:
        yield
    finally:
        if client.http.session:
            await client.http.session.close()


app = discohook.Client.from_env()

async def homepage(_request):
    return FileResponse("index.html", media_type="text/html")


app.add_route(path="/", methods=["GET"], route=homepage)

@app.on_interaction_error
async def on_error(interaction: discohook.Interaction):
    container = discohook.TextDisplay(
        f"""
        > An error occurred while processing your request. The developers have been notified.
        """
    )
    await app.send(os.getenv("LOG_CHANNEL_ID"), container)  # noqa


@app.register
@discohook.command.slash("ping")
async def ping(i: discohook.Interaction):
    """Ping Pong!"""
    await i.response.send("Pong!")


@app.register
@discohook.handler("captcha_response")
async def handle_captcha_response(i: discohook.Interaction, captcha_input: str):
    """Handle the user's response to the captcha."""
    await i.response.send(f"User entered: {captcha_input}")

@app.register
@discohook.command.slash(
    "captcha",
    guild_id=os.getenv("TEST_GUILD_ID"),
)
async def _captcha(i: discohook.Interaction):
    """Generate a captcha image to verify human users."""
    await i.response.defer(ephemeral=True)
    image, captcha_text = generate_captcha()
    container = discohook.Container(
        discohook.TextDisplay(f"Verify you're human by entering the text in the image below"),
        discohook.Separator(),
        discohook.MediaGallery(
            discohook.Media(
                media=discohook.File.from_bytes(image.getvalue(), name="captcha.png", description="Captcha Image"),
            )
        )
    )
    await i.response.followup(container)

