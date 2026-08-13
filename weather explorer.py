import tkinter as tk
from tkinter import messagebox
from urllib.request import urlopen
from urllib.parse import quote
from urllib.error import URLError, HTTPError
import json
from datetime import datetime


# =========================
# COLORS
# =========================

BG_COLOR = "#0F172A"
CARD_COLOR = "#1E293B"
BOX_COLOR = "#334155"

PRIMARY_COLOR = "#38BDF8"
BUTTON_COLOR = "#0284C7"

WHITE = "#F8FAFC"
TEXT_COLOR = "#E2E8F0"
MUTED_COLOR = "#94A3B8"

SUCCESS_COLOR = "#22C55E"
ERROR_COLOR = "#EF4444"


# =========================
# WINDOW
# =========================

root = tk.Tk()
root.title("Weather Explorer")
root.geometry("900x680")
root.minsize(800, 600)
root.configure(bg=BG_COLOR)


# Stores last searched cities
search_history = []


# =========================
# WEATHER CONDITION
# =========================

def get_weather_condition(code):

    conditions = {
        0: ("Clear Sky", "☀️"),

        1: ("Mainly Clear", "🌤️"),
        2: ("Partly Cloudy", "⛅"),
        3: ("Overcast", "☁️"),

        45: ("Foggy", "🌫️"),
        48: ("Foggy", "🌫️"),

        51: ("Light Drizzle", "🌦️"),
        53: ("Drizzle", "🌦️"),
        55: ("Heavy Drizzle", "🌧️"),

        61: ("Light Rain", "🌦️"),
        63: ("Rain", "🌧️"),
        65: ("Heavy Rain", "🌧️"),

        71: ("Light Snow", "🌨️"),
        73: ("Snow", "❄️"),
        75: ("Heavy Snow", "❄️"),

        80: ("Rain Showers", "🌦️"),
        81: ("Rain Showers", "🌧️"),
        82: ("Heavy Rain Showers", "⛈️"),

        95: ("Thunderstorm", "⛈️"),
        96: ("Thunderstorm", "⛈️"),
        99: ("Thunderstorm", "⛈️")
    }

    return conditions.get(code, ("Unknown", "🌍"))


# =========================
# FIND CITY
# =========================

def find_city(city):

    city = city.strip()

    if not city:
        raise ValueError("Please enter a city name.")

    city = quote(city)

    url = (
        "https://geocoding-api.open-meteo.com/v1/search"
        f"?name={city}"
        "&count=1"
        "&language=en"
        "&format=json"
    )

    try:
        with urlopen(url, timeout=10) as response:
            data = json.loads(
                response.read().decode("utf-8")
            )

    except HTTPError as error:
        raise ConnectionError(
            f"Server error: {error.code}"
        )

    except URLError:
        raise ConnectionError(
            "No internet connection."
        )

    except TimeoutError:
        raise ConnectionError(
            "Connection timed out."
        )

    if "results" not in data:
        raise ValueError(
            "City not found. Please check the city name."
        )

    return data["results"][0]


# =========================
# GET WEATHER
# =========================

def get_weather(latitude, longitude):

    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={latitude}"
        f"&longitude={longitude}"
        "&current="
        "temperature_2m,"
        "relative_humidity_2m,"
        "apparent_temperature,"
        "weather_code,"
        "wind_speed_10m"
        "&timezone=auto"
    )

    try:
        with urlopen(url, timeout=10) as response:
            data = json.loads(
                response.read().decode("utf-8")
            )

        return data

    except HTTPError as error:
        raise ConnectionError(
            f"Weather server error: {error.code}"
        )

    except URLError:
        raise ConnectionError(
            "Unable to connect to weather service."
        )

    except TimeoutError:
        raise ConnectionError(
            "Weather request timed out."
        )


# =========================
# SEARCH WEATHER
# =========================

def search_weather(event=None):

    city = city_entry.get().strip()

    if city == "" or city == "Enter city name...":

        show_status(
            "Please enter a city name.",
            ERROR_COLOR
        )

        return

    search_button.config(state="disabled")

    show_status(
        "🔄 Searching...",
        PRIMARY_COLOR
    )

    root.update_idletasks()

    try:

        # Find city coordinates
        location = find_city(city)

        latitude = location["latitude"]
        longitude = location["longitude"]

        # Get weather
        weather = get_weather(
            latitude,
            longitude
        )

        display_weather(
            location,
            weather
        )

    except ValueError as error:

        show_status(
            str(error),
            ERROR_COLOR
        )

        messagebox.showerror(
            "Weather Explorer",
            str(error)
        )

    except ConnectionError as error:

        show_status(
            str(error),
            ERROR_COLOR
        )

        messagebox.showerror(
            "Connection Error",
            str(error)
        )

    except Exception as error:

        show_status(
            "Something went wrong.",
            ERROR_COLOR
        )

        messagebox.showerror(
            "Error",
            str(error)
        )

    finally:

        search_button.config(
            state="normal"
        )


# =========================
# DISPLAY WEATHER
# =========================

def display_weather(location, weather):

    current = weather["current"]

    city = location.get(
        "name",
        "Unknown"
    )

    country = location.get(
        "country",
        "Unknown"
    )

    temperature = current["temperature_2m"]

    feels_like = current["apparent_temperature"]

    humidity = current["relative_humidity_2m"]

    wind_speed = current["wind_speed_10m"]

    weather_code = current["weather_code"]

    timezone = weather.get(
        "timezone",
        "Unknown"
    )

    condition, icon = get_weather_condition(
        weather_code
    )

    # Main information
    location_label.config(
        text=f"📍 {city}, {country}"
    )

    weather_icon.config(
        text=icon
    )

    temperature_label.config(
        text=f"{temperature:.1f}°C"
    )

    condition_label.config(
        text=condition
    )

    # Details
    feels_value.config(
        text=f"{feels_like:.1f}°C"
    )

    humidity_value.config(
        text=f"{humidity}%"
    )

    wind_value.config(
        text=f"{wind_speed:.1f} km/h"
    )

    timezone_value.config(
        text=timezone
    )

    # Add to search history
    add_to_history(city)

    show_status(
        "✅ Weather updated successfully!",
        SUCCESS_COLOR
    )


# =========================
# CLEAR BUTTON
# =========================

def clear_weather():

    city_entry.delete(
        0,
        tk.END
    )

    location_label.config(
        text="📍 Search for a city"
    )

    weather_icon.config(
        text="🌍"
    )

    temperature_label.config(
        text="--°C"
    )

    condition_label.config(
        text="Weather Condition"
    )

    feels_value.config(
        text="--"
    )

    humidity_value.config(
        text="--"
    )

    wind_value.config(
        text="--"
    )

    timezone_value.config(
        text="--"
    )

    show_status(
        "Ready to search.",
        MUTED_COLOR
    )

    city_entry.focus()


# =========================
# STATUS MESSAGE
# =========================

def show_status(message, color):

    status_label.config(
        text=message,
        fg=color
    )


# =========================
# SEARCH HISTORY
# =========================

def add_to_history(city):

    if city in search_history:
        search_history.remove(city)

    search_history.insert(
        0,
        city
    )

    # Keep only 5 cities
    if len(search_history) > 5:
        search_history.pop()

    update_history()


def update_history():

    history_listbox.delete(
        0,
        tk.END
    )

    for city in search_history:

        history_listbox.insert(
            tk.END,
            f"📍 {city}"
        )


# =========================
# LIVE CLOCK
# =========================

def update_clock():

    current_time = datetime.now().strftime(
        "%I:%M:%S %p"
    )

    clock_label.config(
        text=current_time
    )

    root.after(
        1000,
        update_clock
    )


# =========================
# HEADER
# =========================

header = tk.Frame(
    root,
    bg=BG_COLOR
)

header.pack(
    fill="x",
    padx=30,
    pady=20
)


title = tk.Label(
    header,
    text="🌤️ Weather Explorer",
    font=("Arial", 28, "bold"),
    bg=BG_COLOR,
    fg=WHITE
)

title.pack(
    side="left"
)


subtitle = tk.Label(
    header,
    text="Real-time weather information",
    font=("Arial", 11),
    bg=BG_COLOR,
    fg=MUTED_COLOR
)

subtitle.pack(
    side="left",
    padx=15
)


clock_label = tk.Label(
    header,
    text="",
    font=("Arial", 11),
    bg=BG_COLOR,
    fg=MUTED_COLOR
)

clock_label.pack(
    side="right"
)


# =========================
# SEARCH AREA
# =========================

search_card = tk.Frame(
    root,
    bg=CARD_COLOR
)

search_card.pack(
    fill="x",
    padx=30,
    pady=5
)


city_entry = tk.Entry(
    search_card,
    font=("Arial", 15),
    bg=BOX_COLOR,
    fg=WHITE,
    insertbackground=WHITE,
    relief="flat"
)

city_entry.pack(
    side="left",
    fill="x",
    expand=True,
    padx=(20, 10),
    pady=20,
    ipady=10
)

city_entry.insert(
    0,
    "Enter city name..."
)


def remove_placeholder(event):

    if city_entry.get() == "Enter city name...":

        city_entry.delete(
            0,
            tk.END
        )


city_entry.bind(
    "<FocusIn>",
    remove_placeholder
)

city_entry.bind(
    "<Return>",
    search_weather
)


search_button = tk.Button(
    search_card,
    text="🔍 Search",
    font=("Arial", 12, "bold"),
    bg=BUTTON_COLOR,
    fg=WHITE,
    activebackground=PRIMARY_COLOR,
    activeforeground=WHITE,
    relief="flat",
    cursor="hand2",
    command=search_weather
)

search_button.pack(
    side="left",
    padx=5,
    pady=20,
    ipadx=15,
    ipady=8
)


clear_button = tk.Button(
    search_card,
    text="🧹 Clear",
    font=("Arial", 12, "bold"),
    bg=BOX_COLOR,
    fg=WHITE,
    activebackground="#475569",
    activeforeground=WHITE,
    relief="flat",
    cursor="hand2",
    command=clear_weather
)

clear_button.pack(
    side="left",
    padx=(5, 20),
    pady=20,
    ipadx=10,
    ipady=8
)


# =========================
# MAIN AREA
# =========================

main_area = tk.Frame(
    root,
    bg=BG_COLOR
)

main_area.pack(
    fill="both",
    expand=True,
    padx=30,
    pady=15
)


# =========================
# WEATHER CARD
# =========================

weather_card = tk.Frame(
    main_area,
    bg=CARD_COLOR
)

weather_card.pack(
    side="left",
    fill="both",
    expand=True,
    padx=(0, 10)
)


location_label = tk.Label(
    weather_card,
    text="📍 Search for a city",
    font=("Arial", 16, "bold"),
    bg=CARD_COLOR,
    fg=PRIMARY_COLOR
)

location_label.pack(
    pady=(25, 5)
)


weather_icon = tk.Label(
    weather_card,
    text="🌍",
    font=("Arial", 65),
    bg=CARD_COLOR,
    fg=WHITE
)

weather_icon.pack(
    pady=5
)


temperature_label = tk.Label(
    weather_card,
    text="--°C",
    font=("Arial", 48, "bold"),
    bg=CARD_COLOR,
    fg=WHITE
)

temperature_label.pack()


condition_label = tk.Label(
    weather_card,
    text="Weather Condition",
    font=("Arial", 17),
    bg=CARD_COLOR,
    fg=MUTED_COLOR
)

condition_label.pack(
    pady=5
)


# =========================
# DETAIL CARD
# =========================

details_card = tk.Frame(
    main_area,
    bg=CARD_COLOR
)

details_card.pack(
    side="right",
    fill="both",
    expand=True,
    padx=(10, 0)
)


details_title = tk.Label(
    details_card,
    text="📊 Weather Details",
    font=("Arial", 19, "bold"),
    bg=CARD_COLOR,
    fg=WHITE
)

details_title.pack(
    pady=(20, 15)
)


# =========================
# DETAIL BOX
# =========================

def create_detail_box(
    parent,
    icon,
    title_text
):

    box = tk.Frame(
        parent,
        bg=BOX_COLOR
    )

    box.pack(
        fill="x",
        padx=20,
        pady=6
    )

    icon_label = tk.Label(
        box,
        text=icon,
        font=("Arial", 20),
        bg=BOX_COLOR,
        fg=WHITE
    )

    icon_label.pack(
        side="left",
        padx=12,
        pady=12
    )

    text_frame = tk.Frame(
        box,
        bg=BOX_COLOR
    )

    text_frame.pack(
        side="left",
        pady=8
    )

    heading = tk.Label(
        text_frame,
        text=title_text,
        font=("Arial", 10),
        bg=BOX_COLOR,
        fg=MUTED_COLOR
    )

    heading.pack(
        anchor="w"
    )

    value = tk.Label(
        text_frame,
        text="--",
        font=("Arial", 14, "bold"),
        bg=BOX_COLOR,
        fg=WHITE
    )

    value.pack(
        anchor="w"
    )

    return value


feels_value = create_detail_box(
    details_card,
    "🌡️",
    "Feels Like"
)


humidity_value = create_detail_box(
    details_card,
    "💧",
    "Humidity"
)


wind_value = create_detail_box(
    details_card,
    "🌬️",
    "Wind Speed"
)


timezone_value = create_detail_box(
    details_card,
    "🕐",
    "Timezone"
)


# =========================
# SEARCH HISTORY
# =========================

history_title = tk.Label(
    root,
    text="🕘 Recent Searches",
    font=("Arial", 12, "bold"),
    bg=BG_COLOR,
    fg=WHITE
)

history_title.pack(
    anchor="w",
    padx=30
)


history_listbox = tk.Listbox(
    root,
    height=3,
    font=("Arial", 11),
    bg=CARD_COLOR,
    fg=TEXT_COLOR,
    selectbackground=BUTTON_COLOR,
    selectforeground=WHITE,
    relief="flat",
    bd=0
)

history_listbox.pack(
    fill="x",
    padx=30,
    pady=5
)


# =========================
# STATUS
# =========================

status_label = tk.Label(
    root,
    text="Ready to search.",
    font=("Arial", 10),
    bg=BG_COLOR,
    fg=MUTED_COLOR
)

status_label.pack(
    pady=5
)


# =========================
# START APP
# =========================

city_entry.focus()

update_clock()

root.mainloop()