---
title: "AccuWeather"
excerpt: >
  <strong>AccuWeather: Weather Forecast Application</strong><br/>
  <em>Developed a Python-based weather application that retrieves weather data from the AccuWeather API based on a user-specified city, including temperature, weather conditions, and wind information.</em><br/>
  <img src='/images/AccuWeather_01.png' alt='AccuWeather Overview' style='width: 48%; max-width: 250px; margin-right: 8px;'>
  <img src='/images/AccuWeather_02.png' alt='AccuWeather Details' style='width: 48%; max-width: 250px;'>
collection: portfolio
---

**AccuWeather: Weather Forecast Application**

*Developed a Python-based weather application that retrieves weather data from the AccuWeather API based on a user-specified city, including temperature, weather conditions, and wind information.*

<img src="/images/AccuWeather_01.png" alt="AccuWeather Overview" style="width: 48%; max-width: 300px; margin-right: 10px;">
<img src="/images/AccuWeather_02.png" alt="AccuWeather Details" style="width: 48%; max-width: 300px;">

### Source Code

```python
import requests
import tkinter as tk
from tkinter import messagebox
from datetime import datetime

API_KEY = "zpka_a2777a024819471bbfd466c695d73911_f4bb9b8d"
LOCATION_URL = "[http://dataservice.accuweather.com/locations/v1/search](http://dataservice.accuweather.com/locations/v1/search)"
CURRENT_WEATHER_URL = "[http://dataservice.accuweather.com/currentconditions/v1/](http://dataservice.accuweather.com/currentconditions/v1/)"
FORECAST_URL = "[http://dataservice.accuweather.com/forecasts/v1/daily/5day/](http://dataservice.accuweather.com/forecasts/v1/daily/5day/)"


def get_location_key(city_name):
    query = city_name.strip()
    for lang in (None, "th-th"):
        params = {"apikey": API_KEY, "q": query}
        if lang:
            params["language"] = lang

        response = requests.get(LOCATION_URL, params=params, timeout=10)
        if response.status_code != 200:
            try:
                err_msg = response.json().get("Message", f"HTTP {response.status_code}")
            except ValueError:
                err_msg = f"HTTP {response.status_code}"
            raise RuntimeError(f"API แจ้งเตือน: {err_msg}")

        results = response.json()
        if results:
            data = results[0]
            city_label = data.get("EnglishName") or data.get("LocalizedName") or query
            country_id = data.get("Country", {}).get("ID", "")
            full_name = f"{city_label}, {country_id}" if country_id else city_label
            return data["Key"], full_name

    return None, None


def get_current_weather(location_key):
    params = {"apikey": API_KEY, "details": "true"}
    response = requests.get(CURRENT_WEATHER_URL + location_key, params=params, timeout=10)
    if response.status_code != 200:
        raise RuntimeError(f"ดึงสภาพอากาศไม่สำเร็จ (HTTP {response.status_code})")

    data_list = response.json()
    if data_list:
        weather_data = data_list[0]
        wind_kmh = weather_data.get("Wind", {}).get("Speed", {}).get("Metric", {}).get("Value", 0)
        pressure_mb = weather_data.get("Pressure", {}).get("Metric", {}).get("Value", 0)
        temp_val = weather_data.get("Temperature", {}).get("Metric", {}).get("Value", 0)
        realfeel_val = weather_data.get("RealFeelTemperature", {}).get("Metric", {}).get("Value", temp_val)
        vis_val = weather_data.get("Visibility", {}).get("Metric", {}).get("Value", 0)

        return {
            "text": weather_data.get("WeatherText", "Unknown"),
            "icon": weather_data.get("WeatherIcon", 1),
            "is_day": weather_data.get("IsDayTime", True),
            "temp": round(temp_val),
            "realfeel": round(realfeel_val),
            "humidity": weather_data.get("RelativeHumidity", 0),
            "wind_ms": round(wind_kmh / 3.6, 1),
            "pressure_mmhg": round(pressure_mb * 0.750062),
            "uv_index": weather_data.get("UVIndex", 0),
            "uv_text": weather_data.get("UVIndexText", "Low"),
            "visibility": vis_val,
        }
    return None


def get_5day_forecast(location_key):
    params = {"apikey": API_KEY, "metric": "true"}
    response = requests.get(FORECAST_URL + location_key, params=params, timeout=10)
    if response.status_code == 200 and response.json():
        forecast_data = response.json().get("DailyForecasts", [])
        forecast_list = []
        for day in forecast_data:
            date_str = day["Date"].split("T")[0]
            day_name = datetime.strptime(date_str, "%Y-%m-%d").strftime("%a")
            max_temp = round(day.get("Temperature", {}).get("Maximum", {}).get("Value", 0))
            icon_code = day.get("Day", {}).get("Icon", 1)
            forecast_list.append((day_name, max_temp, icon_code))
        return forecast_list
    return []


def get_weather_theme(icon_code, is_day):
    if icon_code in [15, 16, 17, 41, 42]:
        return "#17142b", "#332c59"
    if icon_code in [12, 13, 14, 18, 25, 26, 29, 39, 40]:
        return "#142e47", "#265473"
    if icon_code in [19, 20, 21, 22, 23, 24, 31, 43, 44]:
        return "#27496d", "#5b89b0"
    if icon_code == 30:
        return "#9e3c19", "#d97828"
    if icon_code in [7, 8, 11]:
        return "#324354", "#5c7082"
    if icon_code in [1, 2]:
        return "#145699", "#2a96b8"
    if icon_code in [3, 4, 5, 6]:
        return "#1c4d7a", "#3d7ea6"
    if icon_code in [33, 34, 35, 36, 37, 38] or not is_day:
        return "#071929", "#094e52"
    return "#145699", "#2a96b8"


def blend_hex(hex1, hex2, ratio):
    c1 = tuple(int(hex1.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    c2 = tuple(int(hex2.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    r = int(c1[0] + (c2[0] - c1[0]) * ratio)
    g = int(c1[1] + (c2[1] - c1[1]) * ratio)
    b = int(c1[2] + (c2[2] - c1[2]) * ratio)
    return f"#{r:02x}{g:02x}{b:02x}"


class ModernWeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather App")
        self.root.geometry("420x660")
        self.root.resizable(False, False)

        self.width = 420
        self.height = 660
        self.current_view = "overview"
        self.city_display = ""
        self.current_data = None
        self.forecast_data = []
        self.top_color = "#071929"
        self.bottom_color = "#094e52"

        self.canvas = tk.Canvas(
            self.root,
            width=self.width,
            height=self.height,
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)

        self.setup_search_bar()
        self.apply_theme(self.top_color, self.bottom_color)
        self.render_initial_screen("กรอกชื่อเมืองด้านบนเพื่อดูสภาพอากาศ")

    def setup_search_bar(self):
        self.search_frame = tk.Frame(self.root, bg="#0d283d", bd=0)
        self.canvas.create_window(210, 32, window=self.search_frame, width=360, height=34)

        self.city_entry = tk.Entry(
            self.search_frame,
            font=("Segoe UI", 11),
            bg="#0d283d",
            fg="white",
            insertbackground="white",
            bd=0,
            justify="left"
        )
        self.city_entry.pack(side="left", fill="both", expand=True, padx=(12, 5))
        self.city_entry.bind("<Return>", lambda event: self.on_search())
        self.city_entry.focus()

        self.search_btn = tk.Button(
            self.search_frame,
            text="ค้นหา",
            font=("Segoe UI", 10, "bold"),
            bg="#145a64",
            fg="white",
            activebackground="#1b7480",
            activeforeground="white",
            bd=0,
            cursor="hand2",
            padx=12,
            command=self.on_search
        )
        self.search_btn.pack(side="right", fill="y")

    def apply_theme(self, color1, color2):
        self.top_color = color1
        self.bottom_color = color2
        self.canvas.delete("bg")

        r1, g1, b1 = [c // 256 for c in self.canvas.winfo_rgb(color1)]
        r2, g2, b2 = [c // 256 for c in self.canvas.winfo_rgb(color2)]
        for y in range(self.height):
            ratio = y / self.height
            r = int(r1 + (r2 - r1) * ratio)
            g = int(g1 + (g2 - g1) * ratio)
            b = int(b1 + (b2 - b1) * ratio)
            self.canvas.create_line(
                0, y, self.width, y,
                fill=f"#{r:02x}{g:02x}{b:02x}",
                tags="bg"
            )
        self.canvas.tag_lower("bg")

        entry_bg = blend_hex(color1, "#ffffff", 0.12)
        btn_bg = blend_hex(color1, color2, 0.65)
        btn_active = blend_hex(btn_bg, "#ffffff", 0.15)

        self.search_frame.config(bg=entry_bg)
        self.city_entry.config(bg=entry_bg)
        self.search_btn.config(bg=btn_bg, activebackground=btn_active)

    def render_initial_screen(self, message):
        self.canvas.delete("dynamic")
        today_text = datetime.now().strftime("%A, %B %d")
        self.canvas.create_text(
            210, 88, text=today_text,
            font=("Segoe UI", 13), fill="#d0e4ec", tags="dynamic"
        )
        self.draw_weather_icon(210, 270, 1.35, 3)
        self.canvas.create_text(
            210, 365, text=message,
            font=("Segoe UI", 13), fill="#d0e4ec", tags="dynamic"
        )

    def on_search(self):
        city = self.city_entry.get().strip()
        if not city:
            messagebox.showwarning("แจ้งเตือน", "กรุณาใส่ชื่อเมืองก่อนค้นหา")
            return
        self.fetch_weather(city)

    def fetch_weather(self, city):
        self.render_initial_screen(f"กำลังค้นหา {city}...")
        self.root.update_idletasks()
        try:
            location_key, full_name = get_location_key(city)
            if not location_key:
                self.render_initial_screen("ไม่พบชื่อเมือง ลองพิมพ์เป็นภาษาอังกฤษ")
                messagebox.showerror("ไม่พบข้อมูล", f"ไม่พบชื่อเมือง '{city}' กรุณาลองพิมพ์เป็นภาษาอังกฤษ เช่น Bangkok")
                return

            current = get_current_weather(location_key)
            forecast = get_5day_forecast(location_key)
            if current:
                self.city_display = full_name
                self.current_data = current
                self.forecast_data = forecast
                self.current_view = "overview"

                top_c, bottom_c = get_weather_theme(current["icon"], current["is_day"])
                self.apply_theme(top_c, bottom_c)
                self.render_ui()
        except RuntimeError as err:
            self.render_initial_screen("เกิดข้อผิดพลาดจาก API")
            messagebox.showerror("ข้อผิดพลาดจาก API", str(err))
        except requests.RequestException:
            self.render_initial_screen("เชื่อมต่ออินเทอร์เน็ตไม่สำเร็จ")
            messagebox.showerror("ข้อผิดพลาด", "เชื่อมต่อระบบพยากรณ์อากาศไม่สำเร็จ")

    def toggle_view(self, event=None):
        self.current_view = "details" if self.current_view == "overview" else "overview"
        self.render_ui()

    def draw_cloud(self, cx, cy, scale, width):
        self.canvas.create_arc(
            cx - 45 * scale, cy - 15 * scale,
            cx - 5 * scale, cy + 25 * scale,
            start=90, extent=180, style="arc", outline="white", width=width, tags="dynamic"
        )
        self.canvas.create_arc(
            cx - 30 * scale, cy - 35 * scale,
            cx + 20 * scale, cy + 15 * scale,
            start=0, extent=180, style="arc", outline="white", width=width, tags="dynamic"
        )
        self.canvas.create_arc(
            cx + 5 * scale, cy - 15 * scale,
            cx + 45 * scale, cy + 25 * scale,
            start=270, extent=180, style="arc", outline="white", width=width, tags="dynamic"
        )
        self.canvas.create_line(
            cx - 25 * scale, cy + 25 * scale,
            cx + 25 * scale, cy + 25 * scale,
            fill="white", width=width, capstyle="round", tags="dynamic"
        )

    def draw_sun(self, cx, cy, scale, width):
        r = 18 * scale
        self.canvas.create_oval(
            cx - r, cy - r, cx + r, cy + r,
            outline="white", width=width, tags="dynamic"
        )
        rays = [
            (0, -1), (0, 1), (-1, 0), (1, 0),
            (-0.7, -0.7), (0.7, -0.7), (-0.7, 0.7), (0.7, 0.7)
        ]
        for dx, dy in rays:
            self.canvas.create_line(
                cx + dx * (r + 5 * scale), cy + dy * (r + 5 * scale),
                cx + dx * (r + 12 * scale), cy + dy * (r + 12 * scale),
                fill="white", width=width, capstyle="round", tags="dynamic"
            )

    def draw_moon(self, cx, cy, scale, width):
        r = 18 * scale
        self.canvas.create_arc(
            cx - r, cy - r, cx + r, cy + r,
            start=60, extent=230, style="arc", outline="white", width=width, tags="dynamic"
        )
        self.canvas.create_arc(
            cx - r * 0.4, cy - r * 1.1, cx + r * 1.2, cy + r * 0.5,
            start=110, extent=150, style="arc", outline="white", width=width, tags="dynamic"
        )

    def draw_weather_icon(self, cx, cy, scale, icon_code):
        line_w = 3.2 if scale >= 1.0 else 1.6
        if icon_code in [1, 2, 30]:
            self.draw_sun(cx, cy, scale, line_w)
        elif icon_code in [3, 4, 5, 6]:
            self.draw_sun(cx + 22 * scale, cy - 22 * scale, scale * 0.65, line_w)
            self.draw_cloud(cx - 5 * scale, cy + 5 * scale, scale, line_w)
        elif icon_code in [33, 34]:
            self.draw_moon(cx, cy, scale, line_w)
        elif icon_code in [35, 36, 37, 38]:
            self.draw_moon(cx + 24 * scale, cy - 22 * scale, scale * 0.75, line_w)
            self.draw_cloud(cx - 5 * scale, cy + 5 * scale, scale, line_w)
        elif icon_code in [15, 16, 17, 41, 42]:
            self.draw_cloud(cx, cy - 8 * scale, scale, line_w)
            self.canvas.create_line(
                cx + 2 * scale, cy + 20 * scale,
                cx - 6 * scale, cy + 32 * scale,
                cx + 4 * scale, cy + 32 * scale,
                cx - 4 * scale, cy + 44 * scale,
                fill="white", width=line_w, capstyle="round", joinstyle="round", tags="dynamic"
            )
        elif icon_code in [12, 13, 14, 18, 25, 26, 29, 39, 40]:
            self.draw_cloud(cx, cy - 6 * scale, scale, line_w)
            for offset in [-15, 0, 15]:
                self.canvas.create_line(
                    cx + offset * scale, cy + 24 * scale,
                    cx + (offset - 5) * scale, cy + 36 * scale,
                    fill="white", width=line_w, capstyle="round", tags="dynamic"
                )
        else:
            self.draw_cloud(cx, cy, scale, line_w)

    def render_ui(self):
        self.canvas.delete("dynamic")
        if not self.current_data:
            return

        today_text = datetime.now().strftime("%A, %B %d")
        self.canvas.create_text(
            210, 88, text=today_text,
            font=("Segoe UI", 13), fill="#e2f0f5", tags="dynamic"
        )
        self.canvas.create_text(
            210, 116, text=self.city_display,
            font=("Segoe UI", 16, "bold"), fill="white", tags="dynamic"
        )

        toggle_label = "ดูรายละเอียด ›" if self.current_view == "overview" else "‹ กลับหน้าหลัก"
        btn_id = self.canvas.create_text(
            210, 148, text=toggle_label,
            font=("Segoe UI", 10, "bold"), fill="#b8f2f5", tags="dynamic"
        )
        self.canvas.tag_bind(btn_id, "<Button-1>", self.toggle_view)

        if self.current_view == "overview":
            self.render_overview()
        else:
            self.render_details()

        self.render_forecast_bar()

    def render_overview(self):
        self.draw_weather_icon(210, 255, 1.35, self.current_data["icon"])
        self.canvas.create_text(
            210, 345, text=self.current_data["text"],
            font=("Segoe UI", 14), fill="#e2f0f5", tags="dynamic"
        )
        self.canvas.create_text(
            218, 425, text=f"{self.current_data['temp']}°",
            font=("Segoe UI Light", 78), fill="white", tags="dynamic"
        )

    def render_details(self):
        metrics = [
            ("Wind", f"{self.current_data['wind_ms']} m/s"),
            ("Humidity", f"{self.current_data['humidity']}%"),
            ("Atm pressure", f"{self.current_data['pressure_mmhg']} mmHg"),
            ("RealFeel", f"{self.current_data['realfeel']}°"),
            ("UV Index", f"{self.current_data['uv_index']} ({self.current_data['uv_text']})"),
            ("Visibility", f"{self.current_data['visibility']} km"),
        ]

        line_color = blend_hex(self.top_color, "#ffffff", 0.2)
        start_y = 185
        row_gap = 52
        for idx, (label, value) in enumerate(metrics):
            y = start_y + idx * row_gap
            self.canvas.create_line(
                32, y - 24, 388, y - 24,
                fill=line_color, width=1, tags="dynamic"
            )
            self.canvas.create_text(
                36, y, text=label, anchor="w",
                font=("Segoe UI", 13), fill="#d8ecf2", tags="dynamic"
            )
            self.canvas.create_text(
                384, y, text=value, anchor="e",
                font=("Segoe UI", 13), fill="white", tags="dynamic"
            )

    def render_forecast_bar(self):
        line_color = blend_hex(self.bottom_color, "#ffffff", 0.22)
        self.canvas.create_line(
            25, 515, 395, 515,
            fill=line_color, width=1, tags="dynamic"
        )
        if not self.forecast_data:
            return

        col_width = 360 / len(self.forecast_data)
        start_x = 30 + col_width / 2

        for idx, (day_name, max_temp, icon_code) in enumerate(self.forecast_data):
            cx = start_x + idx * col_width
            self.draw_weather_icon(cx, 550, 0.34, icon_code)
            self.canvas.create_text(
                cx, 588, text=day_name,
                font=("Segoe UI", 11), fill="#d8ecf2", tags="dynamic"
            )
            self.canvas.create_text(
                cx, 618, text=f"{max_temp}°",
                font=("Segoe UI", 12), fill="white", tags="dynamic"
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = ModernWeatherApp(root)
    root.mainloop()
