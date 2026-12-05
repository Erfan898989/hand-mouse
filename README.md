# Finger Mouse --- راهنمای متغیرها

این فایل خلاصه‌ای از متغیرهای قابل تنظیم در `hand_mouse.py`
است.
## پیش‌نیازها

-   ویندوز
-   Python
-   وب‌کم
-   کتابخانه‌های Python زیر:
    -   `mediapipe`
    -   `opencv-python`
    -   `pyautogui`
    -   `pillow`

## نصب

ترمینال را در پوشه پروژه باز کنید و در صورت تمایل یک محیط مجازی بسازید:

``` bash
python -m venv .venv
```

فعال‌سازی محیط مجازی در ویندوز:

``` powershell
.venv\Scripts\activate
```

نصب وابستگی‌ها:

``` bash
python -m pip install --upgrade pip
python -m pip install mediapipe opencv-python pyautogui pillow
```

اگر نسخه نصب‌شده MediaPipe از `mp.solutions` پشتیبانی نکرد، نسخه سازگار
را نصب کنید:

``` bash
python -m pip install mediapipe==0.10.14
```

## اجرا

فایل برنامه را از ترمینال اجرا کنید:

``` bash
python hand_mouse_two_hand_controls_left_scroll.py
```

پس از اجرا، دوربین را انتخاب کنید و وضوح تصویر را از پنجره تنظیمات تغییر
دهید.

یا 

``` 
Run.bat
```

## دوربین و تصویر

-   `CAMERA_INDEX`: شماره دوربین پیش‌فرض.
-   `CAMERA_WIDTH`, `CAMERA_HEIGHT`: وضوح درخواستی دوربین.
-   `RESOLUTIONS`: فهرست رزولوشن‌های قابل انتخاب از منو.
-   `PREVIEW_WIDTH`, `PREVIEW_HEIGHT`: اندازه پیش‌نمایش داخل پنجره.
-   `PROCESSING_WIDTH`: عرض فریمی که برای تشخیص دست پردازش می‌شود؛ مقدار
    کمتر معمولاً پردازش را سبک‌تر می‌کند.
-   `UPDATE_INTERVAL_MS`: فاصله زمانی به‌روزرسانی فریم‌ها بر حسب
    میلی‌ثانیه.

## تشخیص حرکت انگشت‌ها و کلیک

-   `PINCH_THRESHOLD`: حداکثر فاصله شست و اشاره برای تشخیص Pinch معمولی؛
    مقدار بیشتر یعنی تشخیص آسان‌تر.
-   `ALT_TAB_PINCH_THRESHOLD`: آستانه مستقل فاصله شست و انگشت وسط برای
    ژست Alt+Tab.
-   `MANUAL_CLICK_MAX_HOLD`: حداکثر مدت یک Pinch کوتاه در حالت Manual
    برای ثبت ضربه کلیک.
-   `MANUAL_DOUBLE_PINCH_INTERVAL`: حداکثر فاصله زمانی بین دو Pinch برای
    کلیک چپ دوگانه.
-   `MANUAL_CLICK_MOVE_THRESHOLD`: حد حرکت مجاز دست هنگام Pinch کوتاه؛
    برای جداکردن کلیک از حرکت.
-   `LEFT_HAND_RIGHT_CLICK_HOLD`: مدت نگه‌داشتن Pinch دست چپ برای اجرای
    راست‌کلیک.

## حرکت نشانگر موس

-   `RELATIVE_CURSOR_SPEED`: ضریب سرعت حرکت موس؛ مقدار بیشتر یعنی حرکت
    سریع‌تر.
-   `CURSOR_SMOOTHING`: هموارسازی حرکت؛ مقدار بیشتر حرکت را نرم‌تر ولی
    کندتر می‌کند.
-   `CURSOR_DEAD_ZONE`: حداقل تغییر موقعیت دست برای حرکت نشانگر؛ مقدار
    بیشتر لرزش را کمتر می‌کند.

## اسکرول و صدا

-   `GESTURE_DEAD_ZONE`: حداقل جابه‌جایی لازم برای فعال‌شدن اسکرول یا
    تغییر صدا.
-   `SCROLL_DISTANCE_A`, `SCROLL_DISTANCE_B`: محدوده جابه‌جایی دست برای
    تعیین سرعت اسکرول.
-   `SCROLL_SPEED_C`, `SCROLL_SPEED_D`: سرعت اسکرول در جابه‌جایی زیاد و
    کم.
-   `VOLUME_DISTANCE_A`, `VOLUME_DISTANCE_B`: محدوده جابه‌جایی دست برای
    تعیین سرعت تغییر صدا.
-   `VOLUME_SPEED_C`, `VOLUME_SPEED_D`: سرعت تغییر صدا در جابه‌جایی زیاد
    و کم.

## گزینه‌های داخل پنجره

-   `mode_var`: حالت عملکرد برنامه؛ `Auto` یا `Manual`.
-   `main_click_hand_var`: انتخاب دست کلیک اصلی؛ `Right hand` یا
    `Left hand`.

## نکته

فاصله انگشت‌ها با مختصات نرمال‌شده تصویر سنجیده می‌شود، نه سانتی‌متر. برای
تنظیم حساسیت، هر بار مقدار را کم‌کم تغییر بده و آزمایش کن.
