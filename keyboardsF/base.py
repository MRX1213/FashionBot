from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


class KeyBoardsF:
    def __init__(self):
        self.chose_m_button = InlineKeyboardButton(
            text='M',
            callback_data='Male'
        )
        self.chose_f_button = InlineKeyboardButton(
            text='F',
            callback_data='Female'
        )
        self.start_menu = InlineKeyboardMarkup(inline_keyboard=[[self.chose_f_button],
                                                                [self.chose_m_button]
                                                                ])
        self.size_xs = InlineKeyboardButton(
            text='XS or smaller size preferred',
            callback_data='size'
        )
        self.size_s = InlineKeyboardButton(
            text='S size preferred',
            callback_data='size'
        )
        self.size_m = InlineKeyboardButton(
            text='M size preferred',
            callback_data='size'
        )
        self.size_l = InlineKeyboardButton(
            text='L size preferred',
            callback_data='size'
        )
        self.size_xl = InlineKeyboardButton(
            text='XL or larger size preferred',
            callback_data='size'
        )
        self.size_list = InlineKeyboardMarkup(inline_keyboard=[[self.size_xs],
                                                               [self.size_s],
                                                               [self.size_m],
                                                               [self.size_l],
                                                               [self.size_xl]])
        self.waist_s = InlineKeyboardButton(
            text='60-72 (cm)',
            callback_data='waist'
        )
        self.waist_m = InlineKeyboardButton(
            text='68-80 (cm)',
            callback_data='waist'
        )
        self.waist_l = InlineKeyboardButton(
            text='77-88 (cm)',
            callback_data='waist'
        )
        self.waist_xl = InlineKeyboardButton(
            text='82-92 (cm)',
            callback_data='waist'
        )
        self.waist_list = InlineKeyboardMarkup(inline_keyboard=[[self.waist_s],
                                                                [self.waist_m],
                                                                [self.waist_l],
                                                                [self.waist_xl]])
        self.hips_s = InlineKeyboardButton(
            text='85-97 (cm)',
            callback_data='hips'
        )
        self.hips_m = InlineKeyboardButton(
            text='98-106 (cm)',
            callback_data='hips'
        )
        self.hips_l = InlineKeyboardButton(
            text='107-120 (cm)',
            callback_data='hips'
        )
        self.hips_xl = InlineKeyboardButton(
            text='121-135 (cm)',
            callback_data='hips'
        )
        self.hips_list = InlineKeyboardMarkup(inline_keyboard=[[self.hips_s],
                                                               [self.hips_m],
                                                               [self.hips_l],
                                                               [self.hips_xl]])
        self.cat_winter_cloth = InlineKeyboardButton(
            text='Winter Collection',
            callback_data='cat_winter'
        )
        self.cat_summer_cloth = InlineKeyboardButton(
            text='Summer Collection',
            callback_data='cat_summer'
        )
        self.cat_sport_cloth = InlineKeyboardButton(
            text='Sport Collection',
            callback_data='cat_sport'
        )
        self.cat_fancy_cloth = InlineKeyboardButton(
            text='Fancy',
            callback_data='cat_fancy'
        )
        self.cat_casual_cloth = InlineKeyboardButton(
            text='Casual',
            callback_data='cat_casual'
        )
        self.catalog = InlineKeyboardMarkup(inline_keyboard=[[self.cat_winter_cloth],
                                                             [self.cat_summer_cloth],
                                                             [self.cat_sport_cloth],
                                                             [self.cat_fancy_cloth],
                                                             [self.cat_casual_cloth]])
        self.change = InlineKeyboardButton(
            text='Change your photo',
            callback_data='change'
        )
        self.finish = InlineKeyboardButton(
            text='Finish working with FashionBot',
            callback_data='finish'
        )
        self.chose_another = InlineKeyboardButton(
            text='Chose another outfit to try on',
            callback_data='chose_another'
        )
        self.change_btn = InlineKeyboardMarkup(inline_keyboard=[[self.change],
                                                                [self.chose_another],
                                                                [self.finish]])
        self.start = InlineKeyboardButton(
            text='Start',
            callback_data='start'
        )
        self.startKbd = InlineKeyboardMarkup(inline_keyboard=[[self.start]])

        self.next = InlineKeyboardButton(
            text='Next page',
            callback_data='next'
        )
        self.back_to_cat = InlineKeyboardButton(
            text='Back to Categories',
            callback_data='back_to_cat'
        )
