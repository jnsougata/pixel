import contextlib
import os

import discohook
from dotenv import load_dotenv
from starlette.responses import FileResponse
from challenge import generate_captcha
import random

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
async def handle_captcha_response(i: discohook.Interaction, captcha_inputs: list[str]):
    """Handle the user's response to the captcha."""
    await i.response.send(f"User entered: {captcha_inputs}")

@app.register
@discohook.command.slash(
    "captcha",
    guild_id=os.getenv("TEST_GUILD_ID"),
)
async def _captcha(i: discohook.Interaction):
    """Generate a captcha image to verify human users."""
    await i.response.defer(ephemeral=True)
    image, captcha_text = generate_captcha()
    shuffled_captcha_texts = [
        captcha_text,
        ''.join(random.sample(captcha_text, len(captcha_text))),
        ''.join(random.sample(captcha_text, len(captcha_text))),
        ''.join(random.sample(captcha_text, len(captcha_text))),
    ]
    container = discohook.Container(
        discohook.TextDisplay(f"Verify you're human by selecting the text in the image below."),
        discohook.Separator(),
        discohook.MediaGallery(
            discohook.Media(
                media=discohook.File.from_bytes(image.getvalue(), name="captcha.png", description="Captcha Image"),
            )
        ),
        discohook.ActionRow(
            discohook.Select.string(
                discohook.SelectOption(label=shuffled_captcha_texts[0], value=shuffled_captcha_texts[0]),
                discohook.SelectOption(label=shuffled_captcha_texts[1], value=shuffled_captcha_texts[1]),
                discohook.SelectOption(label=shuffled_captcha_texts[2], value=shuffled_captcha_texts[2]),
                discohook.SelectOption(label=shuffled_captcha_texts[3], value=shuffled_captcha_texts[3]),
                placeholder="Select the correct captcha text.",
                max_values=1,
                min_values=1,
                handler=handle_captcha_response
            )
        )
    )
    await i.response.followup(container)

