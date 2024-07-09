from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


class KeyBoardsF:  # Main class of buttons and keyboards
    def __init__(self):
        self.chose_m_button = InlineKeyboardButton(
            text='M',
            callback_data='Male'
        )
        self.chose_f_button = InlineKeyboardButton(
            text='F',
            callback_data='Female'
        )
        self.start_menu = InlineKeyboardMarkup(inline_keyboard=[[self.chose_f_button],  # Menu for Gender choice
                                                                [self.chose_m_button]
                                                                ])
        self.change = InlineKeyboardButton(
            text='Change your photo',
            callback_data='change'
        )
        self.finish = InlineKeyboardButton(
            text='Finish working with FashionBot',
            callback_data='finish'
        )
        self.start = InlineKeyboardButton(
            text='Start',
            callback_data='start'
        )
        self.chose_another = InlineKeyboardButton(
            text='Chose another outfit to try on',
            callback_data='chose_another'
        )
        self.startKbd = InlineKeyboardMarkup(inline_keyboard=[[self.start]])
        
        self.change_btn = InlineKeyboardMarkup(inline_keyboard=[[self.change],  # Menu that appears after user received their picture
                                                                [self.chose_another],  
                                                                [self.finish]])

        self.item1 = InlineKeyboardButton(   # Each of the following items is made to choose a try-on closing, as many as needed can be added. 
            text='1',                        # Those buttons will be reworked in future versions of the bot, percisely when I will be creating the final
            callback_data='item1'            # catalog structure. 
        )
        self.item2 = InlineKeyboardButton(
            text='2',
            callback_data='item2'
        )
        self.item3 = InlineKeyboardButton(
            text='3',
            callback_data='item3'
        )
        self.item4 = InlineKeyboardButton(
            text='4',
            callback_data='item4'
        )
        self.item5 = InlineKeyboardButton(
            text='5',
            callback_data='item5'
        )
        self.item6 = InlineKeyboardButton(
            text='6',
            callback_data='item6'
        )
        self.item7 = InlineKeyboardButton(
            text='7',
            callback_data='item7'
        )
        self.item8 = InlineKeyboardButton(
            text='8',
            callback_data='item8'
        )
        self.item9 = InlineKeyboardButton(
            text='9',
            callback_data='item9'
        )
        self.item10 = InlineKeyboardButton(
            text='10',
            callback_data='item10'
        )
        self.item11 = InlineKeyboardButton(
            text='11',
            callback_data='item11'
        )
        self.item12 = InlineKeyboardButton(
            text='12',
            callback_data='item12'
        )
        self.item13 = InlineKeyboardButton(
            text='13',
            callback_data='item13'
        )
        self.item14 = InlineKeyboardButton(
            text='14',
            callback_data='item14'
        )
        self.item15 = InlineKeyboardButton(
            text='15',
            callback_data='item15'
        )
        self.item16 = InlineKeyboardButton(
            text='16',
            callback_data='item16'
        )
        self.item17 = InlineKeyboardButton(
            text='17',
            callback_data='item17'
        )
        self.item18 = InlineKeyboardButton(
            text='18',
            callback_data='item18'
        )
        self.item19 = InlineKeyboardButton(
            text='19',
            callback_data='item19'
        )
        self.item20 = InlineKeyboardButton(
            text='20',
            callback_data='item20'
        )
        self.item21 = InlineKeyboardButton(
            text='21',
            callback_data='item21'
        )
        self.item22 = InlineKeyboardButton(
            text='22',
            callback_data='item22'
        )
        self.item23 = InlineKeyboardButton(
            text='23',
            callback_data='item23'
        )
        self.item24 = InlineKeyboardButton(
            text='24',
            callback_data='item24'
        )

        self.next = InlineKeyboardButton( # Button for the next page of the catalog
            text='Next page',
            callback_data='next'
        )

        self.previous = InlineKeyboardButton( # Button for the previous page of the catalog 
            text='Previous page',
            callback_data='prev'
        )

        self.catalog1 = InlineKeyboardMarkup(inline_keyboard=[[self.item1, self.item2],  # First page of the current catalog.
                                                              [self.item3, self.item4],  # Catalog and its buttons will be reworked as soon as we come up 
                                                              [self.item5, self.item6],  # with an example of real catalog.
                                                              [self.item7, self.item8],
                                                              [self.item9, self.item10],
                                                              [self.next]])

        self.catalog2 = InlineKeyboardMarkup(inline_keyboard=[[self.item11, self.item12],  # Second page of the current catalog.
                                                              [self.item13, self.item14],
                                                              [self.item15, self.item16],
                                                              [self.item17, self.item18],
                                                              [self.item19, self.item20],
                                                              [self.previous, self.next]])
