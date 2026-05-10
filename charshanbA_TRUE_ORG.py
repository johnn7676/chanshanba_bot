from aiogram import Bot, Dispatcher
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.filters import Command
from aiogram.types import Message
import asyncio

TOKEN = "8603568913:AAH8SWrGoCa6bQip7xRE770-NuEKXVyqEm0"

class Form(StatesGroup):
    year = State()
    month = State()
    day = State()

async def start(message: Message, state: FSMContext):
    await message.answer(
        "Waazzup,Bro 👋\n"
        "Qarang agar berilgan san'a Charshanba kuni bo'lishini tekshirmoqchi bo'lsangiz /charshanba ni ustiga bosing,"
        "Agar tug'ilgan kuningiz qaysi kun ekanligini bilmoqchi bo'lsangiz /birthday ni ustiga bosing."
    )
    await state.clear()

async def birthday(message: Message, state: FSMContext):
    await state.update_data(mode="birthday")
    await message.answer("Tug'ilgan yilingiz:")
    await state.set_state(Form.year)

async def charshanba(message: Message, state: FSMContext):
    await state.update_data(mode="charshanba")
    await message.answer("Tekshirmoqchi bo'lgan yilingiz:")
    await state.set_state(Form.year)

async def year(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Faqat son kiriting.")
        return

    await state.update_data(year=int(message.text))

    data = await state.get_data()

    if data["mode"] == "charshanba":
        await message.answer("Tekshirmoqchi bo'lgan oyingiz:")
    else:
        await message.answer("Tug'ilgan oyingiz:")

    await state.set_state(Form.month)

async def month(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Faqat son kiriting.")
        return

    m = int(message.text)

    if m < 1 or m > 12:
        await message.answer("1 dan 12 gacha kiriting.")
        return

    await state.update_data(month=m)

    data = await state.get_data()

    if data["mode"] == "charshanba":
        await message.answer("Tekshirmoqchi bo'lgan kuningiz:")
    else:
        await message.answer("Tug'ilgan kuningiz:")

    await state.set_state(Form.day)

async def day(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Faqat son kiriting.")
        return

    d = int(message.text)

    data = await state.get_data()

    y = data["year"]
    m = data["month"]
    mode = data["mode"]

    await state.update_data(day=d)

    if m in [1, 3, 5, 7, 8, 10, 12]:
        max_day = 31
    elif m in [4, 6, 9, 11]:
        max_day = 30
    else:
        if (y % 4 == 0 and y % 100 != 0) or (y % 400 == 0):
            max_day = 29
        else:
            max_day = 28

    if d < 1 or d > max_day:
        await message.answer(f"1 dan {max_day} gacha kiriting.")
        return

    # Zeller formulasi
    yy = y
    mm = m

    if mm < 3:
        mm += 12
        yy -= 1

    k = yy % 100
    j = yy // 100

    f = d + (13 * (mm + 1)) // 5 + k + k // 4 + j // 4 - 2 * j
    w = f % 7

    days = [
        "Shanba",
        "Yakshanba",
        "Dushanba",
        "Seshanba",
        "Chorshanba",
        "Payshanba",
        "Juma"
    ]

    if mode == "birthday":
        await message.answer(
            f"🎉 Siz {days[w]} kuni tug'ilgansiz!"
        )
    else:
        if w == 4:
            await message.answer(
                f"Ha, {y}-yil {m}-oyning {d}-kuni Chorshanba."
            )
        else:
            await message.answer(
                f"Yo'q, {y}-yil {m}-oyning {d}-kuni "
                f"Chorshanba emas, {days[w]}."
            )

    await state.clear()

async def main():
    bot = Bot(TOKEN)
    dp = Dispatcher()

    dp.message.register(start, Command("start"))
    dp.message.register(birthday, Command("birthday"))
    dp.message.register(charshanba, Command("charshanba"))

    dp.message.register(year, Form.year)
    dp.message.register(month, Form.month)
    dp.message.register(day, Form.day)

    await dp.start_polling(bot)

asyncio.run(main())