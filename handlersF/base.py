from coreF.config import BOT_TOKEN, ADMIN_ID
from keyboardsF.base import KeyBoardsF
from main import bot, dp
from gradio_client import Client, handle_file
from aiogram import types
from aiogram.types import Message, CallbackQuery, ContentType, InlineKeyboardMarkup, InlineKeyboardButton
import aiohttp
import asyncio
import logging
import os
import re
import requests
import time
import glob

client = Client("ChrisJohnson111/test")


def clean_directory(directory, index):
    """
    Remove all files in the specified directory that contain the given index in their names.

    Args:
    directory (str): The path to the directory to clean.
    index (str): The index to look for in file names.
    """
    # Create the pattern to match files containing the index in their names
    pattern = os.path.join(directory, f"*{index}*")

    # Get the list of all files matching the pattern
    files_to_remove = glob.glob(pattern)

    # Iterate over the list of files and remove them
    for file_path in files_to_remove:
        try:
            os.remove(file_path)
            print(f"Removed: {file_path}")
        except Exception as e:
            print(f"Error removing {file_path}: {e}")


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


def predict_with_processing(background_path, garm_img_path, item_name, message, if_same_file):
    global res_dict
    try:
        count = 0
        client.predict(
            api_name="/onUpload_1"
        )

        client.predict(
            api_name="/onUpload"
        )

        res_test = client.predict(
            cloth_image=handle_file(
                garm_img_path),
            cloth_id={"label": "", "confidences": None},
            pose_image=handle_file(
                background_path),
            pose_id={"label": "", "confidences": None},
            category=item_name.split('.')[0].split('-')[1],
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
            if count <= 5:
                time.sleep(2)
                result = client.predict(api_name='/onLoad')
                count += 1
                error_status = None
            else:
                error_status = 'Failed to retrieve the task, please try again.'
                break

        print(res_test)
        if error_status:
            print(f"Prediction result for {item_name}: {result}")

            print(error_status)
            res_dict[f'{message.from_user.id}'][f'{item_name}'] = 'examples/error.png'
        else:
            print(f"Prediction result for {item_name}: {result}")
            if not if_same_file:
                file_result = download_image(result[1], f'resultImages/result_img_{message.from_user.id}_{item_name}')
            else:
                clean_directory('resultImages', f'{message.from_user.id}')
                file_result = download_image(result[1], f'resultImages/result_img_{message.from_user.id}_{item_name}')
            res_dict[f'{message.from_user.id}'][f'{item_name}'] = f'{file_result}'
            return file_result
    except Exception as e:
        error_message = f"Gradio AppError: {e}"
        print(error_message)


async def image_processing(background_path, message):
    tasks = []
    for button in buttonss:
        if button not in res_dict:
            if button == closing_item:
                continue
            garm_img_path = os.path.abspath(f'Pictures/{button}.jpg')
            task = asyncio.to_thread(
                predict_with_processing,
                background_path,
                garm_img_path,
                button,
                message,
                if_same[f'{message.from_user.id}']
            )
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

gender = {}

pref_size = {}

size_intervals_waist = {}

size_intervals_hips = {}

closing_item = {}

if_same = {}

res_dict = {}

buttonss = []

button_text_cat = {}

picture_folder = '../Bot/Pictures'

file_dict = {}


async def on_startup(dp):  # Function is ready
    await bot.send_message(
        chat_id=ADMIN_ID,
        text='Bot is up!',
        reply_markup=kbd.start_menu
    )


@dp.message_handler(commands=['start'])  # Function is ready
async def start(message: Message):
    global closing_item, res_dict, if_same
    closing_item[f'{message.from_user.id}'] = ''
    res_dict[f'{message.from_user.id}'] = {'holder': True}
    greeting = await bot.send_message(
        chat_id=message.from_user.id,
        text="Hi there! My name is FashionBot. I’m here to help you chose your dream clothes!"
    )
    # kind_ask = await bot.send_message(
    #     chat_id=message.from_user.id,
    #     text="To make the Try-On experience with us as good as possible, "
    #          "we kindly ask you to answer a few questions to ensure each item fits you best. "
    #          "Please provide information about your body metrics and gender below:"
    # )
    await bot.send_message(
        chat_id=message.from_user.id,
        text="Please chose your gender:",
        reply_markup=kbd.start_menu
    )
    if_same[f'{message.from_user.id}'] = False
    # dp.data['kind_ask'] = kind_ask.message_id
    dp.data['greeting'] = greeting.message_id


@dp.callback_query_handler(text='start')  # Function is ready
async def start_cb(message: Message):
    global closing_item, res_dict, if_same
    closing_item[f'{message.from_user.id}'] = ''
    res_dict[f'{message.from_user.id}'] = {'holder': True}
    greeting = await bot.send_message(
        chat_id=message.from_user.id,
        text="Hi there! My name is *** bot. I’m here to help you chose your dream clothes!"
    )
    kind_ask = await bot.send_message(
        chat_id=message.from_user.id,
        text="To make the Try-On experience with us as good as possible, "
             "we kindly ask you to answer a few questions to ensure each item fits you best. "
             "Please provide information about your body metrics and gender below:"
    )
    await bot.send_message(
        chat_id=message.from_user.id,
        text="Please chose your gender:",
        reply_markup=kbd.start_menu
    )
    if_same[f'{message.from_user.id}'] = False
    dp.data['kind_ask'] = kind_ask.message_id
    dp.data['greeting'] = greeting.message_id


@dp.callback_query_handler(text='change')  # Function is ready
async def change(message: Message):
    global if_same, res_dict
    if_same[f'{message.from_user.id}'] = False
    res_dict[f'{message.from_user.id}'] = {}
    await bot.send_message(
        chat_id=message.from_user.id,
        text='Please send a photo you wish to be used as new basis for dressing:'
    )


@dp.message_handler(commands=['metrics'])  # Function is ready
async def send_metrics(query: CallbackQuery):
    photo = []
    filepath_size = 'examples/example_size.jpg'
    photo.append(types.InputMediaPhoto(media=open(filepath_size, 'rb')))
    await bot.send_media_group(
        chat_id=query.from_user.id,
        media=photo
    )
    await bot.send_message(
        chat_id=query.from_user.id,
        text='Here is an example of metrics used in the Bot:'
    )


@dp.callback_query_handler(text='Male')  # Function is ready
async def male(query: CallbackQuery):
    global gender
    gender[f'{query.from_user.id}'] = 'Male'
    await bot.delete_message(chat_id=query.from_user.id, message_id=dp.data['greeting'])
    # await bot.edit_message_text(
    #     chat_id=query.from_user.id,
    #     text='Please chose your preferred size of clothings:',
    #     message_id=query.message.message_id,
    #     reply_markup=kbd.size_list
    # )
    try:
        await bot.delete_message(chat_id=query.from_user.id, message_id=dp.data['kind_ask'])
    except Exception as e:
        print(e)
    await bot.edit_message_text(
        text='Thank you for your information. Please chose the category of clothings items below:',
        chat_id=query.from_user.id,
        message_id=query.message.message_id,
        reply_markup=kbd.catalog
    )


@dp.callback_query_handler(text='Female')  # Function is ready
async def female(query: CallbackQuery):
    global gender
    gender[f'{query.from_user.id}'] = 'Female'
    await bot.delete_message(chat_id=query.from_user.id, message_id=dp.data['greeting'])
    # await bot.edit_message_text(
    #     chat_id=query.from_user.id,
    #     text='Please chose your preferred size of clothings:',
    #     message_id=query.message.message_id,
    #     reply_markup=kbd.size_list
    # )
    try:
        await bot.delete_message(chat_id=query.from_user.id, message_id=dp.data['kind_ask'])
    except Exception as e:
        print(e)
    await bot.edit_message_text(
        text='Thank you for your information. Please chose the category of clothings items below:',
        chat_id=query.from_user.id,
        message_id=query.message.message_id,
        reply_markup=kbd.catalog
    )


@dp.callback_query_handler(text='size')  # Function is ready
async def size_interval(query: CallbackQuery):
    button_text = query.data.split()[0]
    global pref_size
    pref_size[query.from_user.id] = button_text
    await bot.edit_message_text(
        text=f'You have selected {button_text} size as preferred. Now, please chose the interval for your waist metrics below',
        chat_id=query.from_user.id,
        message_id=query.message.message_id,
        reply_markup=kbd.waist_list
    )


@dp.callback_query_handler(text='waist')  # Function is ready
async def hips_size_interval(query: CallbackQuery):
    button_text = query.data.split()[0]
    global size_intervals_waist
    size_intervals_waist[query.from_user.id] = button_text
    await bot.edit_message_text(
        text=f'You have selected {button_text} size interval for waist. Please select size interval for your hips metrics now',
        chat_id=query.from_user.id,
        message_id=query.message.message_id,
        reply_markup=kbd.hips_list
    )


@dp.callback_query_handler(text='hips')  # Function is ready
async def send_categories(query: CallbackQuery):
    button_text = query.data.split()[0]
    global size_intervals_hips
    size_intervals_hips[query.from_user.id] = button_text
    try:
        await bot.delete_message(chat_id=query.from_user.id, message_id=dp.data['kind_ask'])
    except Exception as e:
        print(e)
    await bot.edit_message_text(
        text='Thank you for your information. Please chose the category of clothings items below:',
        chat_id=query.from_user.id,
        message_id=query.message.message_id,
        reply_markup=kbd.catalog
    )


@dp.callback_query_handler(lambda query: query.data.startswith('cat_'))
async def select_category(query: CallbackQuery):
    global button_text_cat
    user_id = str(query.from_user.id)
    button_text_cat[user_id] = query.data.split('_')[1]
    button_text = button_text_cat[user_id]
    print(button_text)
    file_list = list_files_in_directory(picture_folder + f'/{gender[user_id]}' + f'/{button_text}' + '_' + f'{gender[user_id].lower()}')
    file_list.sort(key=numerical_sort_key)  # Sort the file list numerically
    global file_dict
    file_dict[user_id] = {index + 1: file_name for index, file_name in enumerate(file_list)}
    print(file_dict)
    keyboard = InlineKeyboardMarkup(row_width=2)
    buttons = []
    media = []
    for item, value in file_dict[user_id].items():
        file_name = value
        file_path = os.path.join(picture_folder + f'/{gender[user_id]}' + f'/{button_text}' + '_' + f'{gender[user_id].lower()}', file_name)
        media.append(types.InputMediaPhoto(media=open(file_path, 'rb')))
        buttons.append(
            InlineKeyboardButton(f'{item}', callback_data=f'{value}')
        )
    buttons.append(kbd.back_to_cat)
    keyboard.add(*buttons)
    await bot.send_message(chat_id=int(user_id), text='Loading catalog...')
    await bot.delete_message(chat_id=int(user_id), message_id=query.message.message_id)
    media_group = await bot.send_media_group(int(user_id), media=media)
    await bot.send_message(
        text='Choose your what you want to try on today! (Pictures are numbered from left to right)',
        chat_id=query.from_user.id,
        reply_markup=keyboard
    )
    dp.data['media_group_ids'] = [msg.message_id for msg in media_group]


@dp.callback_query_handler(text='chose_another')  # Function is ready
async def chose_another_outfit(query: CallbackQuery):
    await bot.edit_message_text(
        text='Choose your what you want to try on today! (Pictures are numbered from left to right)',
        chat_id=query.from_user.id,
        message_id=query.message.message_id,
        reply_markup=kbd.catalog
    )
    global if_same
    if_same[f'{query.from_user.id}'] = True


@dp.message_handler(commands=['catalog'])  # Function is ready
async def send_photos(message: Message):
    await bot.send_message(
        text='Choose your what you want to try on today! (Pictures are numbered from left to right)',
        chat_id=message.from_user.id,
        reply_markup=kbd.catalog
    )


@dp.callback_query_handler(text='back_to_cat')
async def back_to_category(query: CallbackQuery):
    for message_id in dp.data.get('media_group_ids', []):
        await bot.delete_message(chat_id=query.from_user.id, message_id=message_id)

    await bot.edit_message_text(
        text='Please chose the category of clothings items below:',
        chat_id=query.from_user.id,
        message_id=query.message.message_id,
        reply_markup=kbd.catalog
    )


# @dp.callback_query_handler(text='next')
# async def next_page(message: Message):
#     await bot.send_message(
#         text='Choose your what you want to try on today! (Pictures are numbered from left to right)',
#         chat_id=message.from_user.id,
#         reply_markup=kbd.catalog2
#     )


# @dp.callback_query_handler(text='prev')
# async def previous_page(message: Message):
#     await bot.send_message(
#         text='Choose your what you want to try on today! (Pictures are numbered from left to right)',
#         chat_id=message.from_user.id,
#         reply_markup=kbd.catalog1
#     )


@dp.callback_query_handler(text='finish')  # Function is ready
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

    user_id = str(query.from_user.id)

    button_text = query.data.replace('index', '')
    category = button_text_cat[user_id]
    closing_item[user_id] = f'{button_text}'
    cl_item = closing_item[user_id]

    await query.answer()

    media = []
    filepath_woman = 'examples/example_woman.jpg'
    filepath_man = 'examples/example_man.jpg'
    media.append(types.InputMediaPhoto(media=open(filepath_man, 'rb')))
    media.append(types.InputMediaPhoto(media=open(filepath_woman, 'rb')))
    print(cl_item)

    global if_same
    if not if_same[user_id] and res_dict[user_id] == {'holder': True}:
        await query.message.reply(
            '''
            Please send a full-body picture of you preferably on a plain background. Here are some good examples for you:
            '''
        )
        await bot.send_media_group(
            chat_id=query.from_user.id,
            media=media
        )
    elif not if_same[user_id] and res_dict[user_id] == {}:
        if cl_item in res_dict[user_id]:
            with open(res_dict[user_id][cl_item], 'rb') as file_r:
                await bot.send_photo(query.from_user.id, file_r)

            await query.message.reply(
                text='What would you like to do next?',
                reply_markup=kbd.change_btn
            )
        else:
            await query.message.reply(
                text='''
                Hang on. The AI is working on generating your new outfit. This can take up to 1 minute. Thank you for your patience😊
                '''
            )

            background_path = os.path.abspath(f'../Bot/received_image_{user_id}.png')
            garm_img_path = os.path.abspath(f'../Bot/Pictures/{gender[user_id]}/{category}_{gender[user_id].lower()}/{cl_item}')

            predict_with_processing(background_path, garm_img_path, cl_item, query, if_same[user_id])

            with open(res_dict[f'{query.from_user.id}'][cl_item], 'rb') as file_r:
                await bot.send_photo(query.from_user.id, file_r)

            await query.message.reply(
                text='What would you like to do next?',
                reply_markup=kbd.change_btn
            )
    else:
        if cl_item in res_dict[f'{query.from_user.id}']:
            with open(res_dict[f'{query.from_user.id}'][cl_item], 'rb') as file_r:
                await bot.send_photo(query.from_user.id, file_r)

            await query.message.reply(
                text='What would you like to do next?',
                reply_markup=kbd.change_btn
            )
        else:
            await query.message.reply(
                text='''
                Hang on. The AI is working on generating your new outfit. This can take up to 1 minute. Thank you for your patience😊
                '''
            )

            background_path = os.path.abspath(f'../Bot/received_image_{query.from_user.id}.png')
            garm_img_path = os.path.abspath(f'../Bot/Pictures/{gender[user_id]}/{category}_{gender[user_id].lower()}/{cl_item}')

            predict_with_processing(background_path, garm_img_path, cl_item, query, if_same[f'{query.from_user.id}'])

            with open(res_dict[f'{query.from_user.id}'][cl_item], 'rb') as file_r:
                await bot.send_photo(query.from_user.id, file_r)

            await query.message.reply(
                text='What would you like to do next?',
                reply_markup=kbd.change_btn
            )


@dp.message_handler(content_types=ContentType.PHOTO)
async def handle_photo(message: types.Message):
    user_id = str(message.from_user.id)
    global res_dict
    cl_item = closing_item[user_id]
    category = button_text_cat[user_id]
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
                    file_name = f"received_image_{user_id}.png"
                    with open(file_name, 'wb') as file_rec:
                        file_rec.write(content)

        if if_same[f'{message.from_user.id}']:
            await bot.send_message(
                text='Choose your what you want to try on today! (Pictures are numbered from left to right)',
                chat_id=message.from_user.id,
                reply_markup=kbd.catalog
            )
        elif not if_same[user_id] and res_dict[user_id] == {}:
            await bot.send_message(
                text='Choose your what you want to try on today! (Pictures are numbered from left to right)',
                chat_id=message.from_user.id,
                reply_markup=kbd.catalog
            )
        else:
            await bot.send_message(
                chat_id=message.from_user.id,
                text='''
                    Hang on. The AI is working on generating your new outfit. This can take up to 1 minute. Thank you for your patience😊
                    '''
            )
            background_path = os.path.abspath(f"received_image_{user_id}.png")
            if cl_item in res_dict[user_id]:
                with open(res_dict[user_id][cl_item], 'rb') as file_r:
                    await bot.send_photo(message.chat.id, file_r)

                await bot.send_message(
                    chat_id=message.from_user.id,
                    text='What would you like to do next?',
                    reply_markup=kbd.change_btn
                )
            else:
                garm_img_path = os.path.abspath(f'../Bot/Pictures/{gender[user_id]}/{category}_{gender[user_id].lower()}/{cl_item}')
                predict_with_processing(background_path, garm_img_path, cl_item, message, if_same[user_id])
                try:
                    file_result = res_dict[user_id][cl_item]
                except Exception as e:
                    error_message = f"Gradio AppError: {e}"
                    print(error_message)
                    file_result = f"received_image_{user_id}.png"
                    await bot.send_message(chat_id=ADMIN_ID, text=error_message)
                    await bot.send_message(
                        chat_id=message.from_user.id,
                        text='An error occurred during image processing. Please try again.')

                with open(file_result, 'rb') as file_r:
                    await bot.send_photo(message.chat.id, file_r)
                # asyncio.create_task(image_processing(background_path, message))
                # print('Catalog loaded')

                await bot.send_message(
                    chat_id=message.from_user.id,
                    text='What would you like to do next?',
                    reply_markup=kbd.change_btn
                )
