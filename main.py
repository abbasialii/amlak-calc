import flet as ft

# ================= تابع تبدیل عدد به حروف فارسی =================
def num_to_persian_words(n):
    if n == 0: return "صفر"
    
    ones = ["", "یک", "دو", "سه", "چهار", "پنج", "شش", "هفت", "هشت", "نه"]
    tens = ["", "ده", "بیست", "سی", "چهل", "پنجاه", "شصت", "هفتاد", "هشتاد", "نود"]
    teens = ["ده", "یازده", "دوازده", "سیزده", "چهارده", "پانزده", "شانزده", "هفده", "هجده", "نوزده"]
    hundreds = ["", "صد", "دویست", "سیصد", "چهارصد", "پانصد", "ششصد", "هفتصد", "هشتصد", "نهصد"]
    magnitudes = ["", " هزار", " میلیون", " میلیارد", " هزار میلیارد", " بیلیارد"]
    
    def convert_less_than_1000(num):
        if num == 0: return ""
        res = []
        h = num // 100
        if h > 0: res.append(hundreds[h])
        rem = num % 100
        if 10 <= rem <= 19:
            res.append(teens[rem - 10])
        else:
            t = rem // 10
            if t > 0: res.append(tens[t])
            o = rem % 10
            if o > 0: res.append(ones[o])
        return " و ".join(res)
        
    parts = []
    mag_index = 0
    while n > 0 and mag_index < len(magnitudes):
        chunk = n % 1000
        if chunk > 0:
            chunk_str = convert_less_than_1000(chunk)
            parts.append(chunk_str + magnitudes[mag_index])
        n //= 1000
        mag_index += 1
        
    return " و ".join(reversed(parts))

def main(page: ft.Page):
    # ================= تنظیمات اصلی =================
    page.title = "محاسبه کمیسیون"
    page.window.width = 420
    page.window.height = 800
    page.theme_mode = ft.ThemeMode.LIGHT
    page.rtl = True
    page.padding = 0
    page.bgcolor = "#F2F4F7"

    BLUE_COLOR = "#1D5BBA"

    # مقادیر پیش‌فرض استاندارد
    DEFAULTS = {
        "tax": 10.0,
        "sale1": 0.5,
        "sale_thresh": 50000000,
        "sale2": 0.25,
        "rent_conv": 3.0,
        "rent_comm": 25.0,
    }
    
    def format_input(e):
        raw_value = e.control.value.replace(",", "")
        if raw_value.isdigit():
            e.control.value = f"{int(raw_value):,}"
        else:
            e.control.value = ""
        e.control.update()

    def get_raw_value(formatted_str):
        if not formatted_str: return 0
        return int(formatted_str.replace(",", ""))

    def safe_float(val_str, default=0.0):
        try:
            return float(val_str)
        except ValueError:
            return default

    def fmt_percent(val):
        return f"{val:g}"

    def get_setting(key):
        val = page.client_storage.get(key)
        return float(val) if val is not None else DEFAULTS[key]

    # هدر آبی
    header = ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Icon(ft.icons.HOME, color=ft.colors.WHITE, size=24),
                ft.Text("دستیار هوشمند املاک", size=18, weight=ft.FontWeight.BOLD, color=ft.colors.WHITE)
            ], alignment=ft.MainAxisAlignment.CENTER),
            ft.Text("محاسبه‌گر دقیق کمیسیون و مالیات", size=12, color=ft.colors.WHITE70)
        ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
        bgcolor=BLUE_COLOR,
        height=120,
        border_radius=ft.border_radius.only(bottom_left=35, bottom_right=35),
        padding=ft.padding.only(top=30),
        shadow=ft.BoxShadow(blur_radius=10, color=ft.colors.BLACK12, offset=ft.Offset(0, 5))
    )

    def create_modern_input(label, icon, on_change_func):
        tf = ft.TextField(
            label=label,
            prefix_icon=icon,
            border=ft.InputBorder.NONE,
            bgcolor=ft.colors.TRANSPARENT,
            text_align=ft.TextAlign.LEFT,
            on_change=on_change_func,
            input_filter=ft.InputFilter(allow=True, regex_string=r"[0-9,]"),
            content_padding=15
        )
        container = ft.Container(
            content=tf,
            bgcolor=ft.colors.WHITE,
            border_radius=20,
            shadow=ft.BoxShadow(blur_radius=15, color=ft.colors.BLACK12, offset=ft.Offset(0, 5))
        )
        return tf, container

    def create_setting_field(label_text, default_value, is_currency=False):
        tf = ft.TextField(
            label=label_text,
            value=f"{int(default_value):,}" if is_currency else fmt_percent(default_value),
            bgcolor=ft.colors.TRANSPARENT,
            border=ft.InputBorder.NONE,
            content_padding=15,
            text_align=ft.TextAlign.LEFT,
            input_filter=ft.InputFilter(allow=True, regex_string=r"[0-9,]" if is_currency else r"[0-9.]"),
            on_change=format_input if is_currency else None
        )
        container = ft.Container(
            content=tf,
            bgcolor=ft.colors.WHITE,
            border_radius=15,
            shadow=ft.BoxShadow(blur_radius=8, color=ft.colors.BLACK12, offset=ft.Offset(0, 3)),
            margin=ft.margin.only(bottom=10)
        )
        return container, tf

    # ================= بخش تنظیمات و متغیرها =================
    set_tax_cont, set_tax = create_setting_field("مالیات بر ارزش افزوده (درصد %)", get_setting("tax"))
    set_sale1_cont, set_sale1 = create_setting_field("کمیسیون فروش تا سقف معین (درصد %)", get_setting("sale1"))
    set_thresh_cont, set_thresh = create_setting_field("سقف کمیسیون اول (تومان)", get_setting("sale_thresh"), True)
    set_sale2_cont, set_sale2 = create_setting_field("کمیسیون فروش بالای سقف (درصد %)", get_setting("sale2"))
    set_rent_conv_cont, set_rent_conv = create_setting_field("ضریب تبدیل رهن به اجاره (درصد %)", get_setting("rent_conv"))
    set_rent_comm_cont, set_rent_comm = create_setting_field("سهم کمیسیون از کل اجاره (درصد %)", get_setting("rent_comm"))

    save_msg = ft.Text("", color=ft.colors.GREEN_600, size=13, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER)

    def save_settings(e):
        page.client_storage.set("tax", safe_float(set_tax.value, DEFAULTS["tax"]))
        page.client_storage.set("sale1", safe_float(set_sale1.value, DEFAULTS["sale1"]))
        page.client_storage.set("sale_thresh", get_raw_value(set_thresh.value))
        page.client_storage.set("sale2", safe_float(set_sale2.value, DEFAULTS["sale2"]))
        page.client_storage.set("rent_conv", safe_float(set_rent_conv.value, DEFAULTS["rent_conv"]))
        page.client_storage.set("rent_comm", safe_float(set_rent_comm.value, DEFAULTS["rent_comm"]))
        
        save_msg.color = ft.colors.GREEN_600
        save_msg.value = "✓ تعرفه‌ها ذخیره شدند و در محاسبات اعمال می‌گردند."
        page.update()

    def reset_settings(e):
        set_tax.value = fmt_percent(DEFAULTS["tax"])
        set_sale1.value = fmt_percent(DEFAULTS["sale1"])
        set_thresh.value = f"{int(DEFAULTS['sale_thresh']):,}"
        set_sale2.value = fmt_percent(DEFAULTS["sale2"])
        set_rent_conv.value = fmt_percent(DEFAULTS["rent_conv"])
        set_rent_comm.value = fmt_percent(DEFAULTS["rent_comm"])
        for k, v in DEFAULTS.items():
            page.client_storage.set(k, v)
        save_msg.color = BLUE_COLOR
        save_msg.value = "↺ تنظیمات به مقادیر پیش‌فرض بازگردانده شد."
        page.update()

    settings_view = ft.Column([
        ft.Container(height=5),
        ft.Text("در این بخش می‌توانید تعرفه‌های قانونی اتحادیه را تغییر دهید.", size=12, color=ft.colors.GREY_600),
        ft.Divider(height=10, color=ft.colors.TRANSPARENT),
        set_tax_cont,
        set_sale1_cont,
        set_thresh_cont,
        set_sale2_cont,
        set_rent_conv_cont,
        set_rent_comm_cont,
        save_msg,
        ft.ElevatedButton(
            content=ft.Row([ft.Icon(ft.icons.SAVE), ft.Text("ذخیره تنظیمات", size=16, weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.CENTER),
            bgcolor=ft.colors.GREEN_600, color=ft.colors.WHITE,
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=20), padding=20),
            on_click=save_settings
        ),
        ft.TextButton(
            content=ft.Row([ft.Icon(ft.icons.RESTORE, size=18), ft.Text("بازگشت به پیش‌فرض", size=13)], alignment=ft.MainAxisAlignment.CENTER),
            on_click=reset_settings
        ),
        ft.Container(height=20)
    ], scroll=ft.ScrollMode.AUTO)

    # ================= بخش خرید و فروش =================
    sale_word_txt = ft.Text(value="", size=12, color=BLUE_COLOR, weight=ft.FontWeight.W_500)

    def on_sale_change(e):
        format_input(e)
        val = get_raw_value(e.control.value)
        sale_word_txt.value = f"{num_to_persian_words(val)} تومان" if val > 0 else ""
        page.update()

    sale_input, sale_input_container = create_modern_input("مبلغ کل معامله (تومان)", ft.icons.ACCOUNT_BALANCE_WALLET, on_sale_change)

    s_total_income = ft.Text("۰", size=32, weight=ft.FontWeight.BOLD, color=BLUE_COLOR)
    s_party_share = ft.Text("۰", size=18, weight=ft.FontWeight.BOLD, color=ft.colors.GREY_800)
    s_base_txt = ft.Text("-", size=13, color=ft.colors.GREY_600)
    s_tax_txt = ft.Text("-", size=13, color=ft.colors.GREY_600)

    sale_result_card = ft.Container(
        content=ft.Column([
            ft.Text("مجموع درآمد دفتر", size=13, color=ft.colors.GREY_500),
            s_total_income,
            ft.Divider(color=ft.colors.GREY_200, height=20),
            ft.Text("سهم قابل پرداخت هر طرف", size=13, color=ft.colors.GREY_500),
            s_party_share,
            ft.Container(height=5),
            ft.Row([ft.Icon(ft.icons.CHECK_CIRCLE, size=14, color=ft.colors.GREEN), s_base_txt]),
            ft.Row([ft.Icon(ft.icons.MONETIZATION_ON, size=14, color=ft.colors.RED_400), s_tax_txt]),
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
        bgcolor=ft.colors.WHITE,
        border_radius=25,
        padding=25,
        shadow=ft.BoxShadow(blur_radius=20, color=ft.colors.BLACK12, offset=ft.Offset(0, 10)),
        visible=False
    )

    def calc_sale(e):
        total = get_raw_value(sale_input.value)
        if total == 0: return
        
        thresh = get_raw_value(set_thresh.value)
        r1 = safe_float(set_sale1.value, DEFAULTS["sale1"]) / 100.0
        r2 = safe_float(set_sale2.value, DEFAULTS["sale2"]) / 100.0
        tax_pct = safe_float(set_tax.value, DEFAULTS["tax"])
        tax_rate = tax_pct / 100.0
        
        if total <= thresh:
            base = total * r1
        else:
            base = (thresh * r1) + ((total - thresh) * r2)
            
        tax = base * tax_rate
        final_party = base + tax
        
        s_total_income.value = f"{final_party * 2:,.0f} ₸"
        s_party_share.value = f"{final_party:,.0f} تومان"
        s_base_txt.value = f"کمیسیون خالص: {base:,.0f} تومان"
        s_tax_txt.value = f"مالیات ({fmt_percent(tax_pct)}٪): {tax:,.0f} تومان"
        
        sale_result_card.visible = True
        page.update()

    sale_view = ft.Column([
        ft.Container(height=5),
        sale_input_container,
        ft.Container(content=sale_word_txt, padding=ft.padding.only(right=10)),
        ft.ElevatedButton(
            content=ft.Row([ft.Icon(ft.icons.CALCULATE), ft.Text("مـحـاسـبـه", size=16, weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.CENTER),
            bgcolor=BLUE_COLOR, color=ft.colors.WHITE,
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=20), padding=20),
            on_click=calc_sale
        ),
        ft.Container(height=5),
        sale_result_card
    ], scroll=ft.ScrollMode.AUTO)

    # ================= بخش رهن و اجاره =================
    mortgage_word_txt = ft.Text(value="", size=12, color=BLUE_COLOR, weight=ft.FontWeight.W_500)
    rent_word_txt = ft.Text(value="", size=12, color=BLUE_COLOR, weight=ft.FontWeight.W_500)

    def on_mortgage_change(e):
        format_input(e)
        val = get_raw_value(e.control.value)
        mortgage_word_txt.value = f"{num_to_persian_words(val)} تومان" if val > 0 else ""
        page.update()

    def on_rent_change(e):
        format_input(e)
        val = get_raw_value(e.control.value)
        rent_word_txt.value = f"{num_to_persian_words(val)} تومان" if val > 0 else ""
        page.update()

    mortgage_input, mortgage_container = create_modern_input("مبلغ رهن / پول پیش (تومان)", ft.icons.KEY, on_mortgage_change)
    rent_input, rent_container = create_modern_input("مبلغ اجاره ماهیانه (تومان)", ft.icons.MONETIZATION_ON, on_rent_change)

    r_total_income = ft.Text("۰", size=32, weight=ft.FontWeight.BOLD, color=BLUE_COLOR)
    r_party_share = ft.Text("۰", size=18, weight=ft.FontWeight.BOLD, color=ft.colors.GREY_800)
    r_eq_txt = ft.Text("-", size=13, color=ft.colors.GREY_600)
    r_base_txt = ft.Text("-", size=13, color=ft.colors.GREY_600)
    r_tax_txt = ft.Text("-", size=13, color=ft.colors.GREY_600)

    rent_result_card = ft.Container(
        content=ft.Column([
            ft.Text("مجموع درآمد دفتر", size=13, color=ft.colors.GREY_500),
            r_total_income,
            ft.Divider(color=ft.colors.GREY_200, height=20),
            ft.Text("سهم قابل پرداخت هر طرف", size=13, color=ft.colors.GREY_500),
            r_party_share,
            ft.Container(height=5),
            ft.Row([ft.Icon(ft.icons.SYNC_ALT, size=14, color=BLUE_COLOR), r_eq_txt]),
            ft.Row([ft.Icon(ft.icons.CHECK_CIRCLE, size=14, color=ft.colors.GREEN), r_base_txt]),
            ft.Row([ft.Icon(ft.icons.MONETIZATION_ON, size=14, color=ft.colors.RED_400), r_tax_txt]),
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
        bgcolor=ft.colors.WHITE,
        border_radius=25,
        padding=25,
        shadow=ft.BoxShadow(blur_radius=20, color=ft.colors.BLACK12, offset=ft.Offset(0, 10)),
        visible=False
    )

    def calc_rent(e):
        mortgage = get_raw_value(mortgage_input.value)
        rent = get_raw_value(rent_input.value)
        if mortgage == 0 and rent == 0: return
        
        conv_rate = safe_float(set_rent_conv.value, DEFAULTS["rent_conv"]) / 100.0
        comm_rate = safe_float(set_rent_comm.value, DEFAULTS["rent_comm"]) / 100.0
        tax_pct = safe_float(set_tax.value, DEFAULTS["tax"])
        tax_rate = tax_pct / 100.0
        
        total_rent_base = rent + (mortgage * conv_rate)
        base = total_rent_base * comm_rate
        tax = base * tax_rate
        final_party = base + tax
        
        r_total_income.value = f"{final_party * 2:,.0f} ₸"
        r_party_share.value = f"{final_party:,.0f} تومان"
        r_eq_txt.value = f"اجاره پایه (با تبدیل رهن): {total_rent_base:,.0f} ت"
        r_base_txt.value = f"کمیسیون خالص: {base:,.0f} تومان"
        r_tax_txt.value = f"مالیات ({fmt_percent(tax_pct)}٪): {tax:,.0f} تومان"
        
        rent_result_card.visible = True
        page.update()

    rent_view = ft.Column([
        ft.Container(height=5),
        mortgage_container,
        ft.Container(content=mortgage_word_txt, padding=ft.padding.only(right=10)),
        rent_container,
        ft.Container(content=rent_word_txt, padding=ft.padding.only(right=10)),
        ft.ElevatedButton(
            content=ft.Row([ft.Icon(ft.icons.CALCULATE), ft.Text("مـحـاسـبـه", size=16, weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.CENTER),
            bgcolor=BLUE_COLOR, color=ft.colors.WHITE,
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=20), padding=20),
            on_click=calc_rent
        ),
        ft.Container(height=5),
        rent_result_card
    ], scroll=ft.ScrollMode.AUTO)

    # ================= بخش تبدیل ریال و تومان =================
    c_toman_word = ft.Text("", size=14, color=BLUE_COLOR, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER)
    c_rial_word = ft.Text("", size=14, color=ft.colors.GREY_700, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER)
    
    toman_under_txt = ft.Text(value="", size=12, color=BLUE_COLOR, weight=ft.FontWeight.W_500)
    rial_under_txt = ft.Text(value="", size=12, color=BLUE_COLOR, weight=ft.FontWeight.W_500)

    converter_word_card = ft.Container(
        content=ft.Column([
            ft.Text("معادل حروفی", size=12, color=ft.colors.GREY_500),
            c_toman_word,
            ft.Divider(height=10, color=ft.colors.GREY_200),
            c_rial_word
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
        bgcolor=ft.colors.WHITE,
        border_radius=20,
        padding=20,
        shadow=ft.BoxShadow(blur_radius=15, color=ft.colors.BLACK12, offset=ft.Offset(0, 5)),
        visible=False,
        width=float('inf')
    )

    def update_converter_texts(toman_val, rial_val):
        if toman_val > 0 or rial_val > 0:
            persian_toman = f"{num_to_persian_words(toman_val)} تومان"
            persian_rial = f"{num_to_persian_words(rial_val)} ریال"
            
            c_toman_word.value = persian_toman
            c_rial_word.value = persian_rial
            toman_under_txt.value = persian_toman
            rial_under_txt.value = persian_rial
            converter_word_card.visible = True
        else:
            c_toman_word.value = ""
            c_rial_word.value = ""
            toman_under_txt.value = ""
            rial_under_txt.value = ""
            converter_word_card.visible = False

    def on_convert_rial_change(e):
        format_input(e)
        val = get_raw_value(e.control.value)
        if val > 0:
            toman_val = val // 10
            c_toman_input.value = f"{toman_val:,}"
            update_converter_texts(toman_val, val)
        else:
            c_toman_input.value = ""
            update_converter_texts(0, 0)
        page.update()

    def on_convert_toman_change(e):
        format_input(e)
        val = get_raw_value(e.control.value)
        if val > 0:
            rial_val = val * 10
            c_rial_input.value = f"{rial_val:,}"
            update_converter_texts(val, rial_val)
        else:
            c_rial_input.value = ""
            update_converter_texts(0, 0)
        page.update()

    c_rial_input, c_rial_container = create_modern_input("مبلغ به ریال", ft.icons.MONEY, on_convert_rial_change)
    c_toman_input, c_toman_container = create_modern_input("مبلغ به تومان", ft.icons.ACCOUNT_BALANCE_WALLET, on_convert_toman_change)

    converter_view = ft.Column([
        ft.Container(height=5),
        c_toman_container,
        ft.Container(content=toman_under_txt, padding=ft.padding.only(right=10)),
        ft.Container(
            content=ft.Icon(ft.icons.SWAP_VERT, color=BLUE_COLOR, size=30),
            alignment=ft.alignment.center,
            padding=5
        ),
        c_rial_container,
        ft.Container(content=rial_under_txt, padding=ft.padding.only(right=10)),
        ft.Container(height=15),
        converter_word_card
    ], scroll=ft.ScrollMode.AUTO)

    # ================= منوی تب مدرن بالای صفحه =================
    modern_tabs = ft.Tabs(
        selected_index=0,
        animation_duration=300,
        unselected_label_color=ft.colors.GREY_500,
        label_color=BLUE_COLOR,
        indicator_color=BLUE_COLOR,
        tabs=[
            ft.Tab(text="خرید/فروش", icon=ft.icons.HANDSHAKE, content=ft.Container(content=sale_view, padding=20)),
            ft.Tab(text="رهن/اجاره", icon=ft.icons.HOME_WORK, content=ft.Container(content=rent_view, padding=20)),
            ft.Tab(text="تبدیل واحد", icon=ft.icons.SYNC, content=ft.Container(content=converter_view, padding=20)),
            ft.Tab(text="تنظیمات", icon=ft.icons.SETTINGS, content=ft.Container(content=settings_view, padding=20)),
        ],
        expand=1,
        scrollable=True
    )

    page.add(header, modern_tabs)

ft.app(target=main)
