import tkinter as tk
from tkinter import scrolledtext, messagebox
from datetime import datetime, timedelta
import pytz

lang = "AR"  # اللغة الافتراضية

# دالة لتغيير اللغة
def set_lang(l):
    global lang
    lang = l
    output.insert(tk.END, f"\n[✓] Language set to {('العربية' if l=='AR' else 'English')}\n\n")

# دالة تنسيق المدة
def format_td(td):
    total_seconds = int(td.total_seconds())
    days = total_seconds // 86400
    hours = (total_seconds % 86400) // 3600
    minutes = (total_seconds % 3600) // 60

    if lang == "AR":
        parts = []
        if days > 0: parts.append(f"{days} يوم")
        if hours > 0: parts.append(f"{hours} ساعة")
        if minutes > 0: parts.append(f"{minutes} دقيقة")
        return " و ".join(parts) if parts else "0 دقيقة"
    else:
        parts = []
        if days > 0: parts.append(f"{days}d")
        if hours > 0: parts.append(f"{hours}h")
        if minutes > 0: parts.append(f"{minutes}m")
        return " ".join(parts) if parts else "0m"

# دالة تنسيق الوقت
def format_time(dt):
    if lang == "AR":
        day_names = ["الاثنين","الثلاثاء","الأربعاء","الخميس","الجمعة","السبت","الأحد"]
        month_names = [
            "يناير","فبراير","مارس","أبريل","مايو","يونيو",
            "يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"
        ]
        day_name = day_names[dt.weekday()]
        month_name = month_names[dt.month - 1]

        hour = dt.strftime("%I").lstrip("0") or "12"
        minute = dt.strftime("%M")
        ampm = "صباحًا" if dt.strftime("%p") == "AM" else "مساءً"

        return f"{day_name} {dt.day} {month_name} {dt.year} - {hour}:{minute} {ampm}"
    else:
        return dt.strftime("%A %d %B %Y - %I:%M %p")

# الحساب الأساسي
def clash_boost_calc(now, start_h, start_m, boost_hours, d, h, m):
    remaining = timedelta(days=d, hours=h, minutes=m)
    until_boost = timedelta(hours=start_h, minutes=start_m)

    events = []
    current_time = now + until_boost
    remaining -= until_boost

    day_count = 1
    while remaining.total_seconds() > 0:
        before = remaining
        remaining -= timedelta(hours=boost_hours)
        if remaining.total_seconds() < 0:
            remaining = timedelta(0)
        after = remaining
        events.append((day_count, current_time, before, after))

        if remaining.total_seconds() <= 0:
            break

        current_time += timedelta(days=1)
        remaining -= timedelta(days=1)
        day_count += 1

    return events, current_time + remaining

# دالة الحساب
def calculate():
    try:
        d = int(entry_days.get() or 0)
        h = int(entry_hours.get() or 0)
        m = int(entry_minutes.get() or 0)

        s_h = int(entry_start_hours.get() or 0)
        s_m = int(entry_start_minutes.get() or 0)

        boost_h = int(entry_boost_hours.get() or 8)

        cairo = pytz.timezone("Africa/Cairo")
        now = datetime.now(cairo)

        events, finish_time = clash_boost_calc(now, s_h, s_m, boost_h, d, h, m)

        output.delete(1.0, tk.END)
        for day, time, before, after in events:
            if lang == "AR":
                output.insert(tk.END, f"اليوم {day} - {format_time(time)}\n")
                output.insert(tk.END, f"   المدة قبل الخصم: {format_td(before)}\n")
                output.insert(tk.END, f"   المدة بعد الخصم: {format_td(after)}\n\n")
            else:
                output.insert(tk.END, f"Day {day} - {format_time(time)}\n")
                output.insert(tk.END, f"   Before boost: {format_td(before)}\n")
                output.insert(tk.END, f"   After boost: {format_td(after)}\n\n")

        if lang == "AR":
            output.insert(tk.END, f"⏳ موعد الانتهاء النهائي: {format_time(finish_time)}\n")
        else:
            output.insert(tk.END, f"⏳ Final finish time: {format_time(finish_time)}\n")

    except ValueError:
        messagebox.showerror("خطأ" if lang=="AR" else "Error", "من فضلك أدخل أرقام صحيحة" if lang=="AR" else "Please enter valid numbers")

# دالة Reset
def reset_all():
    entry_days.delete(0, tk.END)
    entry_hours.delete(0, tk.END)
    entry_minutes.delete(0, tk.END)
    entry_start_hours.delete(0, tk.END)
    entry_start_minutes.delete(0, tk.END)
    entry_boost_hours.delete(0, tk.END)
    output.delete(1.0, tk.END)

# GUI
root = tk.Tk()
root.title("Clash of Clans Boost Calculator")

# البناء الأساسي
tk.Label(root, text="مدة البناء / Build time:").grid(row=0, column=0, pady=5, sticky="e")
entry_days = tk.Entry(root, width=5); entry_days.grid(row=0, column=1); tk.Label(root, text="يوم/Day").grid(row=0, column=2)
entry_hours = tk.Entry(root, width=5); entry_hours.grid(row=0, column=3); tk.Label(root, text="ساعة/Hr").grid(row=0, column=4)
entry_minutes = tk.Entry(root, width=5); entry_minutes.grid(row=0, column=5); tk.Label(root, text="دقيقة/Min").grid(row=0, column=6)

# أول مرة البوست هيبقى متاح
tk.Label(root, text="بعد كام وقت يشتغل البوست / Boost starts after:").grid(row=1, column=0, pady=5, sticky="e")
entry_start_hours = tk.Entry(root, width=5); entry_start_hours.grid(row=1, column=1); tk.Label(root, text="ساعة/Hr").grid(row=1, column=2)
entry_start_minutes = tk.Entry(root, width=5); entry_start_minutes.grid(row=1, column=3); tk.Label(root, text="دقيقة/Min").grid(row=1, column=4)

# مدة التسريع
tk.Label(root, text="مدة التسريع (افتراضي 8) / Boost hours (default 8):").grid(row=2, column=0, pady=5, sticky="e")
entry_boost_hours = tk.Entry(root, width=5); entry_boost_hours.grid(row=2, column=1); tk.Label(root, text="ساعة/Hr").grid(row=2, column=2)

# زرار احسب
btn_calc = tk.Button(root, text="احسب / Calculate", command=calculate)
btn_calc.grid(row=3, column=0, columnspan=2, pady=10)

# زرار Reset
btn_reset = tk.Button(root, text="إعادة ضبط / Reset", command=reset_all)
btn_reset.grid(row=3, column=3, columnspan=2, pady=10)

# زرارين للغات
btn_ar = tk.Button(root, text="AR", command=lambda: set_lang("AR"))
btn_ar.grid(row=4, column=0, pady=5)

btn_en = tk.Button(root, text="EN", command=lambda: set_lang("EN"))
btn_en.grid(row=4, column=1, pady=5)

# Output
output = scrolledtext.ScrolledText(root, width=70, height=20)
output.grid(row=5, column=0, columnspan=7, padx=10, pady=10)

root.mainloop()
