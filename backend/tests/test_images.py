"""Photo upload validation, private storage and use in the conversation."""
import pytest

from app.images import ImageValidationError, validate_image
from app.texts import T
from tests.conftest import Chat, make_image

MAX = 5 * 1024 * 1024


@pytest.mark.parametrize("fmt,ctype,ext", [("PNG", "image/png", "png"), ("JPEG", "image/jpeg", "jpg"), ("WEBP", "image/webp", "webp")])
def test_supported_formats_upload(client, store, settings, fmt, ctype, ext):
    chat = Chat(client)
    r = chat.upload(make_image(fmt), f"pet.{ext}", ctype)
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["content_type"] == ctype and body["width"] == 320
    meta = store.images[body["image_id"]]
    assert meta["conversation_id"] == chat.id and meta["storage"] == "local"
    stored = settings.local_upload_dir / meta["key"]
    assert stored.is_file() and stored.read_bytes()[:4] == make_image(fmt)[:4]


def test_declared_type_jpg_alias_accepted():
    assert validate_image(make_image("JPEG"), "image/jpg", MAX).content_type == "image/jpeg"


@pytest.mark.parametrize("data,name,ctype,code", [
    (b"", "empty.png", "image/png", "empty"),
    (b"GIF89a" + b"\x00" * 100, "anim.gif", "image/gif", "unsupported_type"),
    (b"%PDF-1.7 not an image", "doc.png", "image/png", "unsupported_type"),  # renamed file: real bytes checked
    (make_image("PNG")[:200], "cut.png", "image/png", "corrupt"),  # truncated upload
    (make_image("PNG", size=(8, 8)), "tiny.png", "image/png", "too_small"),
])
def test_invalid_uploads_rejected(client, data, name, ctype, code):
    chat = Chat(client)
    r = chat.upload(data, name, ctype)
    assert r.status_code == 400
    assert r.json()["code"] == code
    assert r.json()["message"] == T["photo_invalid"]["en"].format(mb=5)


def test_png_bytes_with_wrong_declared_type_rejected():
    with pytest.raises(ImageValidationError):
        validate_image(make_image("PNG"), "text/html", MAX)


def test_too_large_rejected(client):
    chat = Chat(client)
    big = make_image("PNG") + b"\x00" * (MAX + 10)
    r = chat.upload(big)
    assert r.status_code == 400 and r.json()["code"] == "too_large"


def test_invalid_upload_message_in_owner_language(client):
    chat = Chat(client, "te")
    r = chat.upload(b"not an image", "x.png", "image/png")
    assert r.json()["message"] == T["photo_invalid"]["te"].format(mb=5)


def test_photo_with_message_gets_limited_observation(client):
    chat = Chat(client)
    image_id = chat.upload(make_image("JPEG"), "skin.jpg", "image/jpeg").json()["image_id"]
    body = chat.send("my dog has this red patch on his skin", image_id=image_id)
    assert body["messages"][0]["image_id"] == image_id
    reply = body["messages"][-1]["text"]
    assert reply.startswith(T["photo_note"]["en"])  # can't reliably show the cause, no diagnosis


def test_photo_only_message(client):
    chat = Chat(client)
    image_id = chat.upload(make_image()).json()["image_id"]
    m = chat.send("", image_id=image_id)["messages"][-1]
    assert m["text"] == T["photo_only"]["en"]


def test_extra_photo_does_not_reset_followup_count(client, store):
    chat = Chat(client)
    chat.reply("my cat has hair loss")
    image_id = chat.upload(make_image()).json()["image_id"]
    chat.send("", image_id=image_id)
    assert store.conversations[chat.id]["enquiry"]["followups_asked"] == 2
    assert chat.reply("one more photo", image_id=chat.upload(make_image()).json()["image_id"])["kind"] == "assessment"


def test_images_are_private_to_their_conversation(client):
    owner, stranger = Chat(client), Chat(client)
    image_id = owner.upload(make_image()).json()["image_id"]
    ok = client.get(f"/api/conversations/{owner.id}/images/{image_id}", headers=owner.headers)
    assert ok.status_code == 200 and ok.headers["content-type"] == "image/png"
    assert client.get(f"/api/conversations/{owner.id}/images/{image_id}").status_code == 404
    assert client.get(f"/api/conversations/{stranger.id}/images/{image_id}", headers=stranger.headers).status_code == 404
    assert stranger.send("look", image_id=image_id, expect=400)["code"] == "image_not_found"
    # the upload folder is never served as static files
    assert client.get(f"/.private_uploads/conversations/{owner.id}/{image_id}.png").status_code == 404


def test_storage_key_traversal_blocked(settings):
    from app.images import LocalPrivateStorage
    import asyncio
    storage = LocalPrivateStorage(settings.local_upload_dir)
    with pytest.raises(ValueError):
        asyncio.run(storage.put("../../evil.txt", b"x", "text/plain"))
