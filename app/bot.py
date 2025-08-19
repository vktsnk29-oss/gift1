from __future__ import annotations
import json, time, asyncio
from typing import Optional, List
from telegram import (
    Update, InlineKeyboardMarkup, InlineKeyboardButton, LabeledPrice, BotCommand
)
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, MessageHandler,
    ContextTypes, PreCheckoutQueryHandler, filters, AIORateLimiter
)
from app.config import Config
from app.db import get_session
from app.models import User, Payment, Referral, Purchase, AutobuySettings, BusinessSettings, SeenGift
from sqlalchemy import select, insert, update
from sqlalchemy.exc import IntegrityError

MENU = InlineKeyboardMarkup([
    [InlineKeyboardButton("Каталог подарков", callback_data="catalog:open")],
    [InlineKeyboardButton("Баланс / Реф", callback_data="balance:open")],
])

async def ensure_user(update: Update) -> int:
    u = update.effective_user
    if not u:
        return 0
    async with await get_session() as s:
        row = await s.execute(select(User).where(User.user_id == u.id))
        if not row.scalar_one_or_none():
            await s.execute(insert(User).values(
                user_id=u.id,
                username=u.username,
                first_name=u.first_name,
                last_name=u.last_name,
                stars_balance=0,
                created_at=int(time.time())
            ))
            await s.commit()
    return u.id

def parse_ref_payload(txt: str | None) -> Optional[int]:
    if not txt:
        return None
    for pref in ("ref_", "ref-"):
        if pref in txt:
            try:
                return int(txt.split(pref, 1)[1].split()[0])
            except Exception:
                return None
    return None

async def set_commands(app: Application):
    await app.bot.set_my_commands([
        BotCommand("start", "Старт / реф"),
        BotCommand("catalog", "Каталог подарков"),
        BotCommand("balance", "Баланс / Реферальная"),
        BotCommand("terms", "Условия сервиса"),
        BotCommand("support", "Поддержка"),
        BotCommand("withdraw", "Вывести баланс подарком"),
    ])

# ---- Handlers ----

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = await ensure_user(update)
    ref = parse_ref_payload(update.effective_message.text or "")
    if ref and ref != uid:
        async with await get_session() as s:
            exists = await s.execute(select(Referral).where(Referral.user_id == uid))
            if not exists.scalar_one_or_none():
                await s.execute(insert(Referral).values(
                    user_id=uid, referrer_id=ref, created_at=int(time.time())
                ))
                # also store in users.referrer_id if not set
                await s.execute(update(User).where(User.user_id == uid).values(referrer_id=ref))
                await s.commit()
    await update.effective_message.reply_text(
        "Привет! Покупай подарки вручную или выводи баланс.
Рефералька 5% с пополнений друзей.",
        reply_markup=MENU
    )

async def cmd_terms(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "Условия: вы покупаете цифровые подарки внутри Telegram за звезды (XTR). "
        "Возвраты невозможны, обмен только в рамках доступных функций Telegram."
    )

async def cmd_support(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text("Поддержка: @your_support (рабочие часы 10:00–18:00 UTC+3)")

async def open_catalog(msg, bot):
    gifts = await bot.get_available_gifts()
    rows = []
    for g in gifts.gifts[:20]:
        label = f"🎁 {g.sticker.emoji if getattr(g, 'sticker', None) else ''} {g.star_count}★"
        rows.append([InlineKeyboardButton(label, callback_data=f"gift:{g.id}:{g.star_count}")])
    if not rows:
        rows = [[InlineKeyboardButton("Нет подарков", callback_data="noop")]]
    await msg.reply_text("Каталог подарков:", reply_markup=InlineKeyboardMarkup(rows))

async def on_catalog(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    await open_catalog(q.message, context.bot)

async def on_gift_select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    _, gid, price = q.data.split(":", 2)
    price = int(price)
    payload = json.dumps({"t": "gift", "gift_id": gid})
    prices = [LabeledPrice(label="Gift", amount=price)]  # XTR int
    await context.bot.send_invoice(
        chat_id=q.from_user.id,
        title="Подарок в Telegram",
        description=f"Покупка подарка {gid} за {price}★",
        payload=payload,
        provider_token="",
        currency="XTR",
        prices=prices,
    )

async def precheckout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.pre_checkout_query.answer(ok=True)

async def on_success_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    sp = update.message.successful_payment
    uid = await ensure_user(update)
    charge_id = sp.telegram_payment_charge_id
    # Idempotent insert (unique pk)
    async with await get_session() as s:
        try:
            await s.execute(insert(Payment).values(
                id=charge_id,
                user_id=uid,
                currency=sp.currency,
                total_amount=sp.total_amount,
                created_at=int(time.time())
            ))
            # Referral: 5% only for XTR
            if sp.currency == "XTR":
                ref = await s.execute(select(Referral.referrer_id).where(Referral.user_id == uid))
                ref_id = ref.scalar_one_or_none()
                if ref_id:
                    reward = max(1, int(sp.total_amount * (Config.REFERRAL_PCT/100.0)))
                    await s.execute(update(User).where(User.user_id == ref_id).values(
                        stars_balance=User.stars_balance + reward
                    ))
            await s.commit()
        except IntegrityError:
            # duplicate payment - ignore
            await s.rollback()
    await update.message.reply_text("Оплата успешна ✅ /balance")

async def cmd_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = await ensure_user(update)
    async with await get_session() as s:
        row = await s.execute(select(User.stars_balance).where(User.user_id == uid))
        bal = row.scalar_one_or_none() or 0
        cnt = await s.execute(select(Referral).where(Referral.referrer_id == uid))
        refs = len(cnt.scalars().all())
    link = f"https://t.me/{(await context.bot.get_me()).username}?start=ref_{uid}"
    await update.message.reply_text(f"Баланс: {bal}★\nРефералов: {refs}\nСсылка: {link}")

async def cmd_withdraw(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = await ensure_user(update)
    async with await get_session() as s:
        bal = (await s.execute(select(User.stars_balance).where(User.user_id == uid))).scalar_one_or_none() or 0
    if bal <= 0:
        return await update.message.reply_text("Баланс пуст.")
    gifts = await context.bot.get_available_gifts()
    affordable = [g for g in gifts.gifts if g.star_count <= bal]
    if not affordable:
        return await update.message.reply_text("Нет подарков на твой баланс, попробуй позже.")
    g = sorted(affordable, key=lambda x: x.star_count)[-1]
    ok = await context.bot.send_gift(user_id=uid, gift_id=g.id)
    if ok:
        async with await get_session() as s:
            await s.execute(update(User).where(User.user_id == uid).values(
                stars_balance=User.stars_balance - g.star_count
            ))
            await s.execute(insert(Purchase).values(
                user_id=uid, gift_id=g.id, star_count=g.star_count, status="ok", created_at=int(time.time())
            ))
            await s.commit()
        await update.message.reply_text(f"Вывел {g.star_count}★ подарком 🎁")
    else:
        await update.message.reply_text("Не удалось отправить подарок.")

def build_application() -> Application:
    app = Application.builder().token(Config.BOT_TOKEN).rate_limiter(AIORateLimiter()).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("catalog", lambda u,c: open_catalog(u.message, c.bot)))
    app.add_handler(CommandHandler("balance", cmd_balance))
    app.add_handler(CommandHandler("withdraw", cmd_withdraw))
    app.add_handler(CommandHandler("terms", cmd_terms))
    app.add_handler(CommandHandler("support", cmd_support))
    app.add_handler(CallbackQueryHandler(on_catalog, pattern=r"^catalog:open$"))
    app.add_handler(CallbackQueryHandler(on_gift_select, pattern=r"^gift:"))
    app.add_handler(PreCheckoutQueryHandler(precheckout))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, on_success_payment))
    return app
