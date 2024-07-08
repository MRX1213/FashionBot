from coreF.config import BOT_TOKEN, ADMIN_ID
from gradio_client import Client, file, handle_file  # DO NOT remove file from import list because it will cause errors in code
from aiogram import types
from aiogram.types import Message, CallbackQuery, ContentType
import aiohttp
import asyncio
import logging
from keyboardsF.base import KeyBoardsF
from main import bot, dp
from io import BytesIO
import base64
from PIL import Image
import os
import re
import requests
import time


def download_image(url, save_path):
    try:
        url_pattern = r'<img\s+src="([^"]+)"'
        match = re.search(url_pattern, url)
        if match:
            image_url = match.group(1)
            print(f"Extracted URL: {image_url}")
        else:
            print("No URL found")
            image_url = ''

        response = requests.get(image_url)
        response.raise_for_status()
        with open(save_path, 'wb') as f:
            f.write(response.content)
        print(f"Image downloaded and saved to {save_path}")
        return save_path
    except Exception as e:
        print(f"Failed to download image. Error: {e}")
        return ''


def list_files_in_directory(directory):
    return [file for file in os.listdir(directory) if os.path.isfile(os.path.join(directory, file))]


def numerical_sort_key(file_name):
    match = re.search(r'(\d+)', file_name)
    return int(match.group(1)) if match else float('inf')


def read_image(file_path):
    with open(file_path, "rb") as image_file:
        return BytesIO(image_file.read())


def encode_image_to_base64(image_data):
    buffered = BytesIO()
    image = Image.open(image_data)
    image.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode("utf-8")


def predict_with_processing(background_path, garm_img_path, item_name):
    try:
        client.predict(
            api_name="/onUpload_1"
        )

        client.predict(
            api_name="/onUpload"
        )

        client.predict(
            cloth_image=handle_file(
                garm_img_path),
            cloth_id={"label": "", "confidences": None},
            pose_image=handle_file(
                background_path),
            pose_id={"label": "", "confidences": None},
            category="full_body",
            denoise_steps=20,
            caption="",
            api_name="/onClick"
        )
        result_buffer = client.predict(
            api_name='/onLoad'
        )

        result = client.predict(
            api_name='/onLoad'
        )

        while result[-1] == result_buffer[-1]:
            time.sleep(2)
            result = client.predict(api_name='/onLoad')

        print(f"Prediction result for {item_name}: {result}")
        file_result = download_image(result[1], 'result_img')
        global res_dict
        res_dict[f'{item_name}'] = f'{file_result}'
        return file_result

    except Exception as e:
        error_message = f"Gradio AppError: {e}"
        print(error_message)


client = Client("ChrisJohnson111/test")


async def image_processing(background_path):
    tasks = []
    for button in buttons:
        if button not in res_dict:
            if button == closing_item:
                continue
            garm_img_path = os.path.abspath(f'Pictures/{button}.jpg')
            task = asyncio.to_thread(predict_with_processing, background_path, garm_img_path, button)
            tasks.append(task)
    await asyncio.gather(*tasks)


class Suppress404Filter(logging.Filter):
    def filter(self, record):
        return "/heartbeat" not in record.getMessage()


httpx_logger = logging.getLogger("httpx")
httpx_logger.setLevel(logging.INFO)

httpx_logger.addFilter(Suppress404Filter())

# Set the logging level for your application
logging.basicConfig(level=logging.INFO)

kbd = KeyBoardsF()

gender = ''

closing_item = ''

if_same = False

res_dict = {}

buttons = []

picture_folder = '../Bot/Pictures'

file_list = list_files_in_directory(picture_folder)
file_list.sort(key=numerical_sort_key)  # Sort the file list numerically

file_dict = {index + 1: file_name for index, file_name in enumerate(file_list)}
print(file_dict)


async def on_startup(dp):
    await bot.send_message(
        chat_id=ADMIN_ID,
        text='Bot is up!',
        reply_markup=kbd.start_menu
    )


@dp.message_handler(commands=['start'])
async def start(message: Message):
    await bot.send_message(
        chat_id=message.from_user.id,
        text="Hi there! My name is FashionBot. I’m here to help you chose your dream clothes!"
    )
    await bot.send_message(
        chat_id=message.from_user.id,
        text="Please chose your gender:",
        reply_markup=kbd.start_menu
    )
    global if_same
    if_same = False


@dp.callback_query_handler(text='start')
async def start_cb(message: Message):
    await bot.send_message(
        chat_id=message.from_user.id,
        text="Hi there! My name is *** bot. I’m here to help you chose your dream clothes!"
    )
    await bot.send_message(
        chat_id=message.from_user.id,
        text="Please chose your gender:",
        reply_markup=kbd.start_menu
    )
    global if_same
    if_same = False


@dp.message_handler(commands=['catalog'])
async def send_photos(message: types.Message):
    count = 1
    global if_same
    if_same = False
    if file_dict:
        media = []
        await message.reply("Loading Catalog...")
        for file_pic in file_dict:
            if count <= 10:
                file_name = file_dict[count]
                file_path = os.path.join(picture_folder, file_name)
                count += 1
                media.append(types.InputMediaPhoto(media=open(file_path, 'rb')))
            else:
                pass
        await bot.send_media_group(message.from_user.id, media=media)
    await bot.send_message(
        text='Choose your what you want to try on today! (Pictures are numbered from left to right)',
        chat_id=message.from_user.id,
        reply_markup=kbd.catalog1
    )


@dp.callback_query_handler(text='chose_another')
async def chose_another_outfit(message: types.Message):
    count = 1
    global if_same
    if_same = True
    if file_dict:
        media = []
        await bot.send_message(
            text="Loading Catalog...",
            chat_id=message.from_user.id
        )
        for file_pic in file_dict:
            if count <= 10:
                file_name = file_dict[count]
                file_path = os.path.join(picture_folder, file_name)
                count += 1
                media.append(types.InputMediaPhoto(media=open(file_path, 'rb')))
            else:
                pass
        await bot.send_media_group(message.from_user.id, media=media)
    await bot.send_message(
        text='Choose your what you want to try on today! (Pictures are numbered from left to right)',
        chat_id=message.from_user.id,
        reply_markup=kbd.catalog1
    )


@dp.callback_query_handler(text='change')
async def change(message: Message):
    global if_same
    if_same = False
    await bot.send_message(
        chat_id=message.from_user.id,
        text='Please send a photo you wish to be used as new basis for dressing:'
    )


@dp.callback_query_handler(text='Male')
async def male(message: Message):
    count = 1
    global if_same
    if_same = False
    if file_dict:
        media = []
        await bot.send_message(
            text="Loading catalog...",
            chat_id=message.from_user.id
        )
        for file_pic in file_dict:
            if count <= 10:
                file_name = file_dict[count]
                file_path = os.path.join(picture_folder, file_name)
                count += 1
                media.append(types.InputMediaPhoto(media=open(file_path, 'rb')))
            else:
                pass
        await bot.send_media_group(message.from_user.id, media=media)
    await bot.send_message(
        text='Choose your what you want to try on today! (Pictures are numbered from left to right)',
        chat_id=message.from_user.id,
        reply_markup=kbd.catalog1
    )
    global gender
    gender = 'male'


@dp.callback_query_handler(text='Female')
async def female(message: Message):
    count = 1
    global if_same
    if_same = False
    if file_dict:
        media = []
        await bot.send_message(
            text="Loading catalog...",
            chat_id=message.from_user.id
        )
        for file_pic in file_dict:
            if count <= 10:
                file_name = file_dict[count]
                file_path = os.path.join(picture_folder, file_name)
                count += 1
                media.append(types.InputMediaPhoto(media=open(file_path, 'rb')))
            else:
                pass
        await bot.send_media_group(message.from_user.id, media=media)
    await bot.send_message(
        text='Choose your what you want to try on today! (Pictures are numbered from left to right)',
        chat_id=message.from_user.id,
        reply_markup=kbd.catalog1
    )
    global gender
    gender = 'female'


@dp.callback_query_handler(text='next')
async def next_page(message: Message):
    count = 1
    if file_dict:
        media = []
        await bot.send_message(
            text="Loading catalog...",
            chat_id=message.from_user.id
        )
        for file_pic in file_dict:
            if count <= 10:
                count += 1
            elif 10 < count <= 20:
                file_name = file_dict[count]
                file_path = os.path.join(picture_folder, file_name)
                count += 1
                media.append(types.InputMediaPhoto(media=open(file_path, 'rb')))
            else:
                count += 1
        await bot.send_media_group(message.from_user.id, media=media)
    await bot.send_message(
        text='Choose your what you want to try on today! (Pictures are numbered from left to right)',
        chat_id=message.from_user.id,
        reply_markup=kbd.catalog2
    )


@dp.callback_query_handler(text='prev')
async def previous_page(message: Message):
    count = 1
    if file_dict:
        media = []
        await bot.send_message(
            text="Loading catalog...",
            chat_id=message.from_user.id
        )
        for file_pic in file_dict:
            if count <= 10:
                file_name = file_dict[count]
                file_path = os.path.join(picture_folder, file_name)
                count += 1
                media.append(types.InputMediaPhoto(media=open(file_path, 'rb')))
            else:
                pass
        await bot.send_media_group(message.from_user.id, media=media)
    await bot.send_message(
        text='Choose your what you want to try on today! (Pictures are numbered from left to right)',
        chat_id=message.from_user.id,
        reply_markup=kbd.catalog1
    )


@dp.callback_query_handler(text='finish')
async def finish(message: Message):
    await bot.send_message(
        chat_id=message.from_user.id,
        text='Thank you for using FashionBot, hope to see you again!'
    )

    await bot.send_message(
        chat_id=message.from_user.id,
        text='Press Start to turn on the FashionBot:',
        reply_markup=kbd.startKbd
    )


@dp.callback_query_handler(lambda query: query.data.startswith('item'))
async def handle_item_selection(query: CallbackQuery):
    global closing_item
    button_text = query.data.replace('index', '')
    closing_item = f'{button_text}'

    global buttons
    match = re.search(r'\d+', closing_item)
    number = int(match.group())

    if number in range(1, 10):
        for i in range(1, 11):
            buttons.append(f'item{i}')
            print(buttons[-1])
    elif number in range(10, 20):
        for i in range(10, 21):
            buttons.append(f'item{i}')
            print(buttons[-1])
    else:
        pass
    await query.answer()

    media = []
    filepath_woman = 'examples/example_woman.jpg'
    filepath_man = 'examples/example_man.jpg'
    media.append(types.InputMediaPhoto(media=open(filepath_man, 'rb')))
    media.append(types.InputMediaPhoto(media=open(filepath_woman, 'rb')))
    print(closing_item)

    global if_same
    if not if_same:
        await query.message.reply(
            '''
            Please send a full-body picture of you preferably on a plain background. Here are some good examples for you:
            '''
        )
        await bot.send_media_group(
            chat_id=query.from_user.id,
            media=media
        )
    else:
        if closing_item in res_dict:
            with open(res_dict[closing_item], 'rb') as file_r:
                await bot.send_photo(query.from_user.id, file_r)

            await query.message.reply(
                text='What would you like to do next?',
                reply_markup=kbd.change_btn
            )
        else:
            await query.message.reply(
                text='''
                Hang on. The AI is working on generating your new outfit. This can take up to 40 seconds. Thank you for your patience😊
                '''
            )

            background_path = os.path.abspath(f'../Bot/received_image_{query.from_user.id}.png')
            garm_img_path = os.path.abspath(f'../Bot/Pictures/{closing_item}.jpg')

            asyncio.create_task(predict_with_processing(background_path, garm_img_path, closing_item))

            with open(res_dict[closing_item], 'rb') as file_r:
                await bot.send_photo(query.from_user.id, file_r)

            await query.message.reply(
                text='What would you like to do next?',
                reply_markup=kbd.change_btn
            )


@dp.message_handler(content_types=ContentType.PHOTO)
async def handle_photo(message: types.Message):
    global res_dict
    await bot.send_message(
        chat_id=message.from_user.id,
        text='''
        Hang on. The AI is working on generating your new outfit. This can take up to 40 seconds. Thank you for your patience😊
        '''
    )

    if len(message.photo) > 0:
        photo = message.photo[-1]
        file_info = await bot.get_file(photo.file_id)
        file_path = file_info.file_path
        file_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"

        await message.reply("Image received. Processing...")

        async with aiohttp.ClientSession() as session:
            async with session.get(file_url) as response:
                if response.status == 200:
                    content = await response.read()
                    file_name = f"received_image_{message.from_user.id}.png"
                    with open(file_name, 'wb') as file_rec:
                        file_rec.write(content)

        background_path = os.path.abspath(f"received_image_{message.from_user.id}.png")

        if closing_item in res_dict:
            with open(res_dict[closing_item], 'rb') as file_r:
                await bot.send_photo(message.chat.id, file_r)

            await bot.send_message(
                chat_id=message.from_user.id,
                text='What would you like to do next?',
                reply_markup=kbd.change_btn
            )
        else:
            garm_img_path = os.path.abspath(f'Pictures/{closing_item}.jpg')
            predict_with_processing(background_path, garm_img_path, closing_item)
            try:
                file_result = res_dict[closing_item]
            except Exception as e:
                error_message = f"Gradio AppError: {e}"
                print(error_message)
                file_result = f"received_image_{message.from_user.id}.png"
                await bot.send_message(chat_id=ADMIN_ID, text=error_message)

            with open(file_result, 'rb') as file_r:
                await bot.send_photo(message.chat.id, file_r)

            asyncio.create_task(image_processing(background_path))
            print('Catalog loaded')

            await bot.send_message(
                chat_id=message.from_user.id,
                text='What would you like to do next?',
                reply_markup=kbd.change_btn
            )
