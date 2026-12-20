import asyncio
import logging
import os
import telebot
from io import BytesIO

import qrcode
from aiogram import Bot, Dispatcher, F
from aiogram.enums import ChatType
from aiogram.filters import CommandStart
from aiogram.types import Message, BufferedInputFile
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("8610577319:AAGVrU66AfjX5EEuQVL93kfj6d-va-YxcKA")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не найден в переменных окружения")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def generate_qr_code(data: str) -> BufferedInputFile:
    """Генерирует QR-код и возвращает его как файл для отправки."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)

    return BufferedInputFile(buffer.getvalue(), filename="qrcode.png")


async def make_download_link(file_id: str) -> str:
    """Получить прямую ссылку на файл по его file_id."""
    file = await bot.get_file(file_id)
    return f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file.file_path}"


@dp.message(CommandStart())
async def cmd_start(message: Message):
    if message.chat.type != ChatType.PRIVATE:
        return
    await message.answer(
        "Привет! Я умею:\n\n"
        "1. Генерировать QR-коды — просто отправь текст или ссылку.\n"
        "2. Делать ссылки на файлы — отправь документ.\n"
        "3. Делать ссылки на видео — отправь видео или кружок.\n"
        "4. Делать ссылки на фото — отправь картинку."
    )


@dp.message(F.chat.type == ChatType.PRIVATE, F.text)
async def handle_text_for_qr(message: Message):
    user_text = message.text
    if user_text.startswith("/"):
        return

    await message.bot.send_chat_action(message.chat.id, "upload_photo")

    try:
        qr_file = generate_qr_code(user_text)
        await message.answer_photo(
            photo=qr_file,
            caption=f"QR-код для: {user_text}",
        )
    except Exception as e:
        logging.exception("Ошибка генерации QR")
        await message.answer(f"Ошибка: {e}")


@dp.message(F.chat.type == ChatType.PRIVATE, F.document)
async def handle_document_for_link(message: Message):
    document = message.document
    await message.bot.send_chat_action(message.chat.id, "typing")

    try:
        link = await make_download_link(document.file_id)
        await message.answer(
            f"Файл: {document.file_name}\n"
            f"Размер: {document.file_size} байт\n\n"
            f"Ссылка:\n{link}\n\n"
            f"Ссылка действует около часа."
        )
    except Exception as e:
        logging.exception("Ошибка генерации ссылки (документ)")
        await message.answer(f"Не удалось создать ссылку: {e}")


@dp.message(F.chat.type == ChatType.PRIVATE, F.video)
async def handle_video_for_link(message: Message):
    video = message.video
    await message.bot.send_chat_action(message.chat.id, "typing")

    try:
        link = await make_download_link(video.file_id)
        await message.answer(
            f"Видео\n"
            f"Размер: {video.file_size} байт\n"
            f"Длительность: {video.duration} сек\n\n"
            f"Ссылка:\n{link}\n\n"
            f"Ссылка действует около часа."
        )
    except Exception as e:
        logging.exception("Ошибка генерации ссылки (видео)")
        await message.answer(f"Не удалось создать ссылку: {e}")


@dp.message(F.chat.type == ChatType.PRIVATE, F.video_note)
async def handle_video_note_for_link(message: Message):
    video_note = message.video_note
    await message.bot.send_chat_action(message.chat.id, "typing")

    try:
        link = await make_download_link(video_note.file_id)
        await message.answer(
            f"Кружок (видеосообщение)\n"
            f"Размер: {video_note.file_size} байт\n"
            f"Длительность: {video_note.duration} сек\n\n"
            f"Ссылка:\n{link}\n\n"
            f"Ссылка действует около часа."
        )
    except Exception as e:
        logging.exception("Ошибка генерации ссылки (кружок)")
        await message.answer(f"Не удалось создать ссылку: {e}")


@dp.message(F.chat.type == ChatType.PRIVATE, F.photo)
async def handle_photo_for_link(message: Message):
    photo = message.photo[-1]
    await message.bot.send_chat_action(message.chat.id, "typing")

    try:
        link = await make_download_link(photo.file_id)
        await message.answer(
            f"Фото\n"
            f"Размер: {photo.file_size} байт\n\n"
            f"Ссылка:\n{link}\n\n"
            f"Ссылка действует около часа."
        )
    except Exception as e:
        logging.exception("Ошибка генерации ссылки (фото)")
        await message.answer(f"Не удалось создать ссылку: {e}")


async def main():
    logging.basicConfig(level=logging.INFO)
    print("Бот запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())