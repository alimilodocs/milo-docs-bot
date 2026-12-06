"""
Milo Docs Bot — بوت تليجرام لقناة Milo Docs
قصص حقيقية غامضة من التاريخ، بصوت عربي، بدون وجه.

التشغيل:
    pip install -r requirements.txt
    export BOT_TOKEN="التوكن من @BotFather"
    python bot.py

التوكن يُقرأ من متغير البيئة BOT_TOKEN فقط، ولا يُكتب أبداً داخل الكود.
الدفع بنجوم تليجرام (Stars) بعملة XTR عبر send_invoice.
"""

import logging
import os

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    PreCheckoutQueryHandler,
    filters,
)

# ---------- الإعدادات ----------
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN")

# سعر القصة الحصرية بالنجوم (50 نجمة)
PREMIUM_PRICE_STARS = 50
PREMIUM_PAYLOAD = "premium_story_tutankhamun"

# الروابط الرسمية
YOUTUBE_CHANNEL = "https://www.youtube.com/channel/UC8o9bOmxGVrfqcrh-iWpuWA"
WEBSITE = "https://milo-docs.vercel.app"
VIDEO_CITADEL = "https://youtu.be/emC9_kj2j2o"
VIDEO_RAMSES = "https://youtu.be/Fh2ELQwCHmE"

# ---------- المحتوى ----------

WELCOME_TEXT = (
    "أهلاً بيك في *Milo Docs* يا صديقي 👻\n\n"
    "هنا قصص حقيقية غامضة من التاريخ، أغرب من الخيال.\n"
    "فيديوهاتنا على يوتيوب بصوت عربي وبدون وجه، كل فيديو 8-12 دقيقة.\n\n"
    "👑 البوت ده بتاع علي — هو اللي عامله.\n\n"
"اختار من القايمة تحت:"
)

HELP_TEXT = (
    "🆘 *مساعدة — Milo Docs Bot*\n\n"
    "/start — القايمة الرئيسية\n"
    "/stories — القصص المجانية\n"
    "/premium — القصة الحصرية المدفوعة\n"
    "/vip — الاشتراك الشهري VIP\n"
    "/links — روابط القناة والموقع\n"
    "/help — المساعدة دي\n\n"
    "الدفع بالنجوم ⭐ من داخل تليجرام، آمن ومباشر، "
    "ولو حصلت أي مشكلة في الدفع ابعتلنا على قناة يوتيوب."
)

FREE_STORIES_TEXT = (
    "📚 *القصص المجانية*\n\n"
    "1️⃣ *مذبحة القلعة* — 8 دقائق\n"
    "ليلة واحدة في القلعة غيّرت تاريخ مصر… 470 مملوك دخلوا القلعة، "
    "ومحدش خرج منها حي.\n\n"
    "2️⃣ *رمسيس الثاني* — 8 دقائق\n"
    "الملك اللي الشمس بتزوره مرتين في السنة، "
    "وتتعامد على تماثيله في أبو سنبل يومي 22 فبراير و22 أكتوبر."
)

VIP_TEXT = (
    "👑 *اشتراك VIP الشهري*\n\n"
    "اشتراك VIP بيفتحلك:\n"
    "✅ كل القصص الحصرية الكاملة\n"
    "✅ الفيديوهات قبل النشر على يوتيوب\n"
    "✅ التصويت على القصة الجاية\n"
    "✅ بدون إعلانات ولا انتظار\n\n"
    "الاشتراك بيكون بالنجوم ⭐ من داخل تليجرام.\n"
    "القصص الحصرية الفردية سعرها 50 نجمة، "
    "والاشتراك الشهري هيتفعّل قريب — تابع القناة عشان تعرف أول ما ينزل.\n\n"
    "💡 ابدأ بقصة حصرية واحدة من /premium وجرب بنفسك."
)

LINKS_TEXT = (
    "🔗 *روابط Milo Docs*\n\n"
    "📺 يوتيوب: " + YOUTUBE_CHANNEL + "\n"
    "🌐 الموقع الرسمي: " + WEBSITE + "\n\n"
    "اشترك في القناة وفعّل الجرس عشان يوصلك كل جديد."
)

PREMIUM_TEASER = (
    "🔒 *قصة حصرية: لعنة مقبرة توت عنخ آمون*\n\n"
    "في نوفمبر 1922، فتح هوارد كارتر مقبرة فرعون صغير مات وعنده 19 سنة…\n"
    "وبعدها بدأت الوفيات الغامضة واحدة ورا التانية.\n"
    "هل كانت لعنة حقيقية؟ ولا صدفة؟ ولا حاجة تالتة محدش قالها؟\n\n"
    "القصة الكاملة (~600 كلمة) متاحة بالنجوم ⭐\n"
    "💰 السعر: 50 نجمة فقط\n\n"
    "دوس «اشتري القصة ⭐» تحت للدفع، وبعد الدفع هتوصلك القصة كاملة فوراً."
)

# القصة الحصرية الكاملة (~600 كلمة) — تُرسل فقط بعد نجاح الدفع
PREMIUM_STORY = """🔓 *لعنة مقبرة توت عنخ آمون — القصة الكاملة*

في 4 نوفمبر 1922، وقف عالم الآثار البريطاني هوارد كارتر قدام سلمة حجرية مدفونة تحت الرمل في وادي الملوك. كان بيدوّر بقاله سنين عن مقبرة فرعون صغير مات وعنده 19 سنة بس، واسمه توت عنخ آمون. اللورد كارنارفون، اللي كان بيموّل الحفر، كان خلاص قرر يوقف التمويل. دي كانت آخر فرصة.

كارتر نزل السلم، ولقى باب مختوم بختم ملكي سليم. قلبه كان بيدق. يوم 26 نوفمبر، عمل فتحة صغيرة في الباب، ومد شمعة، وبص جوّه. كارنارفون سأله من وراه: «شايف حاجة؟» فقال كارتر الجملة اللي دخلت التاريخ: «أيوه… حاجات جميلة.»

جوّه كانت كنوز ذهب، عربات، كراسي، وتماثيل… مقبرة كاملة لم تُمس من أكتر من 3 آلاف سنة. لكن على باب المقبرة، حسب الروايات اللي انتشرت بعد كده، كان فيه نقش بيقول: «الموت هيضرب بجناحيه السريعين كل من يزعج سلام الملك.» محدش أثبت إن النقش ده كان موجود فعلاً، لكن اللي حصل بعد كده خلا الناس تصدق أي حاجة.

بعد 5 شهور بس، في 5 أبريل 1923، مات اللورد كارنارفون في القاهرة. السبب الرسمي: قرصة بعوضة اتلوثت، وبعدها تسمم في الدم. بس الغريب إن في نفس لحظة وفاته، النور قطع عن القاهرة كلها، وكلبه المفضل في إنجلترا عوّى ومات في نفس اللحظة. الصحف الإنجليزية كتبت بخط عريض: «لعنة الفرعون.»

وبعدها بدأت القايمة تطول. جورج جاي، اللي كان مع كارتر في فتح المقبرة، مات سنة 1924. آرثر ميس، خبير فك الخيوط والمومياوات، مات مسموم بالزرنيخ. ريتشارد بيثيل، سكرتير كارنارفون، مات فجأة وهو نايم. والده انتحر بعدها من الحزن. ألبرت ليتهجو، مدير المتحف المصري، مات وهو بيفحص المومياء. حتى الكلب… حتى النور اللي قطع.

العلماء بعد كده قالوا: مفيش لعنة، فيه فطريات وبكتيريا عاشت آلاف السنين في مقبرة مقفولة، وأول ما اتفتحت، اللي دخل استنشقها، وجهازه المناعي مقدرش عليها. ودراسات حديثة فعلاً لقت فطريات زي الأسبرجيلوس في مقابر مغلقة. لكن التفسير ده مقدرش يجاوب على كل حاجة: ليه مات ناس مادخلوش المقبرة أصلاً؟ وليه مات اللورد بالطريقة دي بالظبط بعد 5 شهور؟

وفي تفاصيل أصغر خلت الحكاية تكبر أكتر. كارتر كان عنده كناري أصفر في بيته في الأقصر، وفي يوم فتح المقبرة، دخلت كوبرا البيت وبلعت الكناري. العمال المصريين قالوا على طول: الكوبرا دي هي رمز الملك، جاية تنتقم. وصحيفة مصرية كتبت إن الكوبرا هي حارس المقبرة اللي صحى بعد 3 آلاف سنة. كارتر نفسه ضحك من الحكاية، لكن العمال بطلوا يضحكوا خالص.

وفيه اسم تاني اتضاف للقايمة: إيفلين هربرت، بنت اللورد كارنارفون، اللي كانت موجودة يوم فتح المقبرة. اتقال إنها ماتت بعد كده بسنين قليلة، واتقال كمان إن فيه أعضاء من فريق الحفر ماتوا في حوادث غريبة: واحد وقع من حصان، وواحد مات بالحمى، وواحد انتحر. كل مرة الصحف كانت بتجمع الأسماء دي في قايمة واحدة وتكتب فوقها: «ضحايا اللعنة.»

العلماء اللي درسوا الموضوع بعد سنين طويلة قالوا حاجة مهمة: القايمة دي نفسها كانت مضللة. معظم اللي ماتوا كانوا كبار في السن، أو ماتوا بأمراض معروفة في وقتها، أو بعد سنين طويلة من فتح المقبرة. ولو حسبتها صح، نسبة الوفيات بين اللي دخلوا المقبرة كانت عادية جداً، مش أعلى من أي مجموعة ناس تانية في نفس العمر. بس محدش كان بيسمع الكلام ده، لأن «لعنة الفرعون» كانت بتبيع جرايد أكتر بكتير من «البكتيريا والفطريات».

وفيه نقطة تانية محدش بيتكلم عنها كتير: توت عنخ آمون نفسه مات صغير، 19 سنة، ومومياؤه كانت في حالة غريبة — جسمه متكسر، ورجله مكسورة، وجمجمته فيها كسر. بعض الدراسات قالت إنه مات في حادثة عربية حربية، وبعضها قال ملاريا، وبعضها قال إنه اتقتل. يعني الفرعون الصغير نفسه مات موتة غامضة قبل ما مقبرته تتفتح بـ3 آلاف سنة.

والأغرب من كل ده: هوارد كارتر نفسه، أول واحد دخل المقبرة، وأكتر واحد اتعرض لأي حاجة جوّاها… عاش لحد سنة 1939، ومات وعنده 64 سنة، موتة طبيعية. هو اللي فتح الباب، وهو اللي خرج سليم.

فهل كانت لعنة انتقائية بتختار ضحاياها؟ ولا صدفة إعلامية كبرتها الصحف عشان تبيع؟ ولا كان فيه فعلاً حاجة مستنيّة 3 آلاف سنة… ولسه مستنيّة؟

مقبرة توت عنخ آمون لسه موجودة في وادي الملوك، ومومياؤه لسه نايمة هناك لحد النهاردة. واللي بيزورها بيحس بنفس الإحساس اللي حسّه كارتر أول مرة: إن فيه حاجة قديمة… وبتتفرج عليك.
"""

# ---------- لوحات الأزرار ----------

def main_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("📚 القصص المجانية", callback_data="stories")],
            [InlineKeyboardButton("🔒 القصة الحصرية ⭐", callback_data="premium")],
            [InlineKeyboardButton("👑 اشتراك VIP", callback_data="vip")],
            [InlineKeyboardButton("🔗 روابط القناة والموقع", callback_data="links")],
        ]
    )


def stories_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("▶️ مذبحة القلعة (يوتيوب)", url=VIDEO_CITADEL)],
            [InlineKeyboardButton("▶️ رمسيس الثاني (يوتيوب)", url=VIDEO_RAMSES)],
            [InlineKeyboardButton("🔒 القصة الحصرية ⭐", callback_data="premium")],
            [InlineKeyboardButton("⬅️ رجوع للقايمة", callback_data="menu")],
        ]
    )


def premium_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("⭐ اشتري القصة — 50 نجمة", callback_data="buy_premium")],
            [InlineKeyboardButton("⬅️ رجوع للقايمة", callback_data="menu")],
        ]
    )


def back_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("⬅️ رجوع للقايمة", callback_data="menu")]]
    )


# ---------- المعالجات (Handlers) ----------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """أمر /start — الترحيب والقايمة الرئيسية."""
    await update.message.reply_text(
        WELCOME_TEXT, reply_markup=main_menu_keyboard(), parse_mode="Markdown"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """أمر /help."""
    await update.message.reply_text(HELP_TEXT, parse_mode="Markdown")


async def stories_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """أمر /stories — القصص المجانية."""
    await update.message.reply_text(
        FREE_STORIES_TEXT, reply_markup=stories_keyboard(), parse_mode="Markdown"
    )


async def premium_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """أمر /premium — عرض القصة الحصرية."""
    await update.message.reply_text(
        PREMIUM_TEASER, reply_markup=premium_keyboard(), parse_mode="Markdown"
    )


async def vip_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """أمر /vip — معلومات الاشتراك."""
    await update.message.reply_text(
        VIP_TEXT, reply_markup=back_keyboard(), parse_mode="Markdown"
    )


async def links_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """أمر /links — روابط القناة والموقع."""
    await update.message.reply_text(
        LINKS_TEXT, reply_markup=back_keyboard(), parse_mode="Markdown"
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالجة ضغطات أزرار القايمة."""
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "menu":
        await query.edit_message_text(
            WELCOME_TEXT, reply_markup=main_menu_keyboard(), parse_mode="Markdown"
        )
    elif data == "stories":
        await query.edit_message_text(
            FREE_STORIES_TEXT, reply_markup=stories_keyboard(), parse_mode="Markdown"
        )
    elif data == "premium":
        await query.edit_message_text(
            PREMIUM_TEASER, reply_markup=premium_keyboard(), parse_mode="Markdown"
        )
    elif data == "vip":
        await query.edit_message_text(
            VIP_TEXT, reply_markup=back_keyboard(), parse_mode="Markdown"
        )
    elif data == "links":
        await query.edit_message_text(
            LINKS_TEXT, reply_markup=back_keyboard(), parse_mode="Markdown"
        )
    elif data == "buy_premium":
        # إرسال فاتورة بالنجوم (XTR) — 50 نجمة
        await context.bot.send_invoice(
            chat_id=query.message.chat_id,
            title="لعنة مقبرة توت عنخ آمون",
            description="القصة الحصرية الكاملة من Milo Docs (~600 كلمة).",
            payload=PREMIUM_PAYLOAD,
            provider_token="",  # فارغ مع نجوم تليجرام (XTR)
            currency="XTR",
            prices=[LabeledPrice("قصة حصرية", PREMIUM_PRICE_STARS)],
        )
        await query.answer("تم إرسال الفاتورة ⭐ — كمّل الدفع وهيوصلك المحتوى فوراً.")


async def pre_checkout_handler(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """تأكيد الدفع قبل خصم النجوم."""
    query = update.pre_checkout_query
    if query.invoice_payload != PREMIUM_PAYLOAD:
        await query.answer(ok=False, error_message="فاتورة غير معروفة، حاول تاني.")
        return
    await query.answer(ok=True)


async def successful_payment_handler(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """بعد نجاح الدفع — إرسال القصة الكاملة وفتح الوصول."""
    payment = update.message.successful_payment
    if payment.invoice_payload == PREMIUM_PAYLOAD:
        context.user_data["premium_unlocked"] = True
        await update.message.reply_text(
            "✅ تم الدفع بنجاح! القصة الحصرية بقت ملكك ⭐\n\n" + PREMIUM_STORY,
            parse_mode="Markdown",
        )
    else:
        await update.message.reply_text("تم استلام الدفع، شكراً ليك!")


async def unknown_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """أي رسالة نصية غير معروفة — رد لطيف وتوجيه للقايمة."""
    if context.user_data.get("premium_unlocked"):
        await update.message.reply_text(
            "القصة الحصرية مفتوحة ليك بالفعل 🔓\nاكتب /premium عشان تشوفها تاني، أو /start للقايمة."
        )
    else:
        await update.message.reply_text(
            "اكتب /start عشان تشوف القايمة، أو /help للمساعدة 🙂"
        )


# ---------- التشغيل ----------

def main() -> None:
    if not BOT_TOKEN:
        raise SystemExit(
            "❌ مفيش توكن! حط التوكن في متغير البيئة BOT_TOKEN الأول.\n"
            "مثال: export BOT_TOKEN=\"123456:ABC...\" ثم شغّل: python bot.py"
        )
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("stories", stories_command))
    app.add_handler(CommandHandler("premium", premium_command))
    app.add_handler(CommandHandler("vip", vip_command))
    app.add_handler(CommandHandler("links", links_command))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(PreCheckoutQueryHandler(pre_checkout_handler))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown_message))

    logger.info("Milo Docs Bot شغال…")
    # وضع Webhook للاستضافة الدائمة (مثل Render): لو متغير WEBHOOK_URL أو
    # RENDER_EXTERNAL_URL موجود، البوت بيستقبل التحديثات عن طريق Webhook.
    # غير كده بيشتغل Polling عادي (للتشغيل على جهازك).
    webhook_base = os.environ.get("WEBHOOK_URL") or os.environ.get(
        "RENDER_EXTERNAL_URL"
    )
    if webhook_base:
        port = int(os.environ.get("PORT", "10000"))
        app.run_webhook(
            listen="0.0.0.0",
            port=port,
            url_path=BOT_TOKEN,
            webhook_url=f"{webhook_base.rstrip('/')}/{BOT_TOKEN}",
            allowed_updates=Update.ALL_TYPES,
        )
    else:
        app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
