import contextlib
import os

import discohook
from dotenv import load_dotenv
from starlette.responses import FileResponse
from starlette.staticfiles import StaticFiles

load_dotenv()


@contextlib.asynccontextmanager
async def lifespan(client: discohook.Client):
    try:
        yield
    finally:
        if client.http.session:
            await client.http.session.close()


app = discohook.Client.from_env()

app.mount("/assets", StaticFiles(directory="assets"), name="assets")

async def homepage(_request):
    return FileResponse("index.html", media_type="text/html")


app.add_route(path="/", methods=["GET"], route=homepage)


@app.on_interaction_error
async def on_error(interaction: discohook.Interaction):
    container = discohook.TextDisplay(
        """
        > An error occurred while processing your request. The developers have been notified.
        """
    )
    await app.send(os.getenv("LOG_CHANNEL_ID"), container)  # noqa


@app.register
@discohook.command.slash("ping")
async def ping(i: discohook.Interaction):
    """Ping Pong"""
    await i.response.send("Pong!")

