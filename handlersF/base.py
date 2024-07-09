# This is the main fail of the bot's code. Everything here interacts with user and user's data in different ways. From sending menues 
# and handling photos to sending API calls and processing results. 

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


def download_image(url, save_path):  # Download image function dounloads the result img from outfitchanger website as soon as the result is available there.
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
    # Support function for sorting current 
    # catalog in the most confortable for working with it way.


def numerical_sort_key(file_name): # Main function for sorting current catalog of clothing items.
    match = re.search(r'(\d+)', file_name)
    return int(match.group(1)) if match else float('inf')


def read_image(file_path):  # Unused function for now. May be removed later on if won't find any usage for it.
    with open(file_path, "rb") as image_file:
        return BytesIO(image_file.read())


def encode_image_to_base64(image_data):  # Unused function for now. May be removed later on if won't find any usage for it.
    buffered = BytesIO()
    image = Image.open(image_data)
    image.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode("utf-8")


def predict_with_processing(background_path, garm_img_path, item_name):  # Main function for sending API requests. 
    try:
        client.predict(  # Uploads garment here
            api_name="/onUpload_1"
        )

        client.predict(  # And uploads person picture here
            api_name="/onUpload"
        )

        client.predict(  # Predict fucntion analyzes both uploaded pictures and creats the output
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
        result_buffer = client.predict(  # Previous outputs are stored here (function made due to specifics of outfitchanger API scheme.
            api_name='/onLoad'
        )

        result = client.predict(  # Possible current output
            api_name='/onLoad'
        )

        while result[-1] == result_buffer[-1]:  # Check whether the current output is awailable for downloading or no
            time.sleep(2)
            result = client.predict(api_name='/onLoad')

        print(f"Prediction result for {item_name}: {result}")
        file_result = download_image(result[1], 'result_img')
        global res_dict
        res_dict[f'{item_name}'] = f'{file_result}'  # Result is being saved in a matrix for future instant access
        return file_result

    except Exception as e:
        error_message = f"Gradio AppError: {e}"
        print(error_message)


client = Client("ChrisJohnson111/test")


async def image_processing(background_path):  # Function that creats a number of separeted threads to increas the output speed
    tasks = []
    for button in buttons:
        if button not in res_dict:
            if button == closing_item:
                continue
            garm_img_path = os.path.abspath(f'Pictures/{button}.jpg')
            task = asyncio.to_thread(predict_with_processing, background_path, garm_img_path, button)
            tasks.append(task)
    await asyncio.gather(*tasks)


class Suppress404Filter(logging.Filter):  # Debugging class, for developer's use only
    def filter(self, record):  # Rewritten filter method to clean up the consol.
        return "/heartbeat" not in record.getMessage()


httpx_logger = logging.getLogger("httpx")
httpx_logger.setLevel(logging.INFO)

httpx_logger.addFilter(Suppress404Filter())

# Set the logging level for your application
logging.basicConfig(level=logging.INFO)

kbd = KeyBoardsF()

gender = ''  # Gender global parameter. Will be reworked in future updates.

closing_item = '' # Current clothing item that is being requested. Will be reworked in future updates

if_same = False # Supporting parameter that lets user change their photo in the bot

res_dict = {} # Clothing matrix. Pictures related to clothing items are saved here for instant access

buttons = [] # Supporting array for debugging and current catalog usage. Will be reworked in future updates

picture_folder = '../Bot/Pictures' # Main folder for catalog items

file_list = list_files_in_directory(picture_folder)
file_list.sort(key=numerical_sort_key)  # Sort the file list numerically

# Sorting method to associate buttons pressed by user with items in the catalog
file_dict = {index + 1: file_name for index, file_name in enumerate(file_list)} 
print(file_dict)


async def on_startup(dp): # Message sent to admin on startup
    await bot.send_message(
        chat_id=ADMIN_ID,
        text='Bot is up!',
        reply_markup=kbd.start_menu
    )


@dp.message_handler(commands=['start'])
async def start(message: Message): # Function that reacts to /start command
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
async def start_cb(message: Message): # Function that reacts to Start button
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
async def send_photos(message: types.Message): # Function that summons catalog. Will be reworked in future updates
    count = 1
    global if_same
    if_same = False
    if file_dict:
        media = []
        await message.reply("Loading Catalog...")
        for file_pic in file_dict:  # Sorting current catalog dictionary to send only 10 images (Maximum telegram media sender can handle at a time).
            if count <= 10:         # Similar structure present in some other function through the code. Will be reworked and transfered to a separate function in future updates.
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
async def chose_another_outfit(message: types.Message): # Function that handles user's choice to change an item he wants to try on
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
async def change(message: Message): # Function that handles user's choice to change his current photo
    global if_same
    if_same = False
    await bot.send_message(
        chat_id=message.from_user.id,
        text='Please send a photo you wish to be used as new basis for dressing:'
    )


@dp.callback_query_handler(text='Male')
async def male(message: Message): # Handler for Male gender. Will be reworked in future updates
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
async def female(message: Message): # Handler for Female gender. Will be reworked in future updates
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
async def next_page(message: Message): # Function to change the page to the next one. Will be ABSOLUTELY changed in future updates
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
async def previous_page(message: Message): # Function to change the page to the previous one. Will be ABSOLUTELY changed in future updates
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
async def finish(message: Message): # Function to stop working with the Bot. May be revoked in future updates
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
async def handle_item_selection(query: CallbackQuery): # Function that handles and processes item selection. 
    global closing_item
    button_text = query.data.replace('index', '') # Data from button received and saved for future use
    closing_item = f'{button_text}' 

    global buttons
    match = re.search(r'\d+', closing_item) # Regular expressions used to sort 
    number = int(match.group())

    if number in range(1, 10): # List of buttons on the first catalog page for debugging purpose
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
    filepath_woman = 'examples/example_woman.jpg' # Sending examples of how a photo should look like
    filepath_man = 'examples/example_man.jpg'
    media.append(types.InputMediaPhoto(media=open(filepath_man, 'rb')))
    media.append(types.InputMediaPhoto(media=open(filepath_woman, 'rb')))
    print(closing_item)

    global if_same
    if not if_same: # If its a first time user uses the bot, he is asked to send the picture similar to examples sent below
        await query.message.reply(
            '''
            Please send a full-body picture of you preferably on a plain background. Here are some good examples for you:
            '''
        )
        await bot.send_media_group(
            chat_id=query.from_user.id,
            media=media
        )
    else: # If user have used bot before:
        if closing_item in res_dict:
            with open(res_dict[closing_item], 'rb') as file_r: # Check if output that we need is already in picture matrix
                await bot.send_photo(query.from_user.id, file_r)

            await query.message.reply(
                text='What would you like to do next?',
                reply_markup=kbd.change_btn
            )
        else: # if not, inform user that his request is being processed
            await query.message.reply(
                text='''
                Hang on. The AI is working on generating your new outfit. This can take up to 40 seconds. Thank you for your patience😊
                '''
            )

            background_path = os.path.abspath(f'../Bot/received_image_{query.from_user.id}.png')
            garm_img_path = os.path.abspath(f'../Bot/Pictures/{closing_item}.jpg')

            asyncio.create_task(predict_with_processing(background_path, garm_img_path, closing_item)) # Creating a request to AI via predict function

            with open(res_dict[closing_item], 'rb') as file_r:
                await bot.send_photo(query.from_user.id, file_r) # Send the result to user

            await query.message.reply(  # What-to-do-next menu
                text='What would you like to do next?',
                reply_markup=kbd.change_btn
            )


@dp.message_handler(content_types=ContentType.PHOTO)
async def handle_photo(message: types.Message):  # Function that handles the photo received from user
    global res_dict
    await bot.send_message(  # Hang on message
        chat_id=message.from_user.id,
        text='''
        Hang on. The AI is working on generating your new outfit. This can take up to 40 seconds. Thank you for your patience😊
        '''
    )

    if len(message.photo) > 0:  #Checks if there is photo in sent message
        photo = message.photo[-1]
        file_info = await bot.get_file(photo.file_id)
        file_path = file_info.file_path
        file_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"

        await message.reply("Image received. Processing...")

        async with aiohttp.ClientSession() as session:  # Downloading photo from telegram
            async with session.get(file_url) as response:
                if response.status == 200:
                    content = await response.read()
                    file_name = f"received_image_{message.from_user.id}.png"
                    with open(file_name, 'wb') as file_rec:
                        file_rec.write(content)

        background_path = os.path.abspath(f"received_image_{message.from_user.id}.png")  # Photo path is being saved

        if closing_item in res_dict:  # Check if needed item is in picture matrix
            with open(res_dict[closing_item], 'rb') as file_r:
                await bot.send_photo(message.chat.id, file_r)

            await bot.send_message(
                chat_id=message.from_user.id,
                text='What would you like to do next?',
                reply_markup=kbd.change_btn
            )
        else: # If not, we form the request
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

            asyncio.create_task(image_processing(background_path)) # After our main request is done, we move on to background image processing
            print('Catalog loaded')

            await bot.send_message(
                chat_id=message.from_user.id,
                text='What would you like to do next?',
                reply_markup=kbd.change_btn
            )
