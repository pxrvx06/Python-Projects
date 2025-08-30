import customtkinter as ctk
import tkinter.messagebox as messagebox
import requests
import random
import os
import json
import time
from io import BytesIO
from PIL import Image, ImageTk

OMDB_API_KEY = '38a2ad38'
OMDB_URL = 'http://www.omdbapi.com/'
HISTORY_FILE = 'search_history.json'
FAVORITES_FILE = 'favorites.json'

ctk.set_appearance_mode("light")

POPULAR_MOVIES = [
    "Inception", "The Matrix", "Titanic", "The Godfather", "Pulp Fiction",
    "The Dark Knight", "Forrest Gump", "Fight Club", "Interstellar", "Gladiator",
    "Avatar", "The Shawshank Redemption", "Avengers: Endgame", "Joker", "La La Land",
    # Action
    "Die Hard", "Mad Max: Fury Road", "John Wick", "Mission: Impossible", "The Avengers",
    # Drama
    "The Green Mile", "Schindler's List", "12 Angry Men", "Goodfellas", "The Silence of the Lambs",
    # Comedy
    "The Grand Budapest Hotel", "Superbad", "Bridesmaids", "Shaun of the Dead", "The Hangover",
    # Sci-Fi
    "Blade Runner", "The Terminator", "Back to the Future", "Alien", "The Martian",
    # Horror
    "The Shining", "Halloween", "A Nightmare on Elm Street", "The Exorcist", "Get Out",
    # Romance
    "The Notebook", "Eternal Sunshine of the Spotless Mind", "Before Sunrise", "Casablanca", "Roman Holiday",
    # Thriller
    "Se7en", "Gone Girl", "The Usual Suspects", "Memento", "Shutter Island",
    # Adventure
    "Indiana Jones", "Jurassic Park", "The Lord of the Rings", "Pirates of the Caribbean", "National Treasure"
]

# Genre-specific movie lists for better recommendations
GENRE_MOVIES = {
    "Action": ["Die Hard", "Mad Max: Fury Road", "John Wick", "Mission: Impossible", "The Avengers", "Black Panther", "Wonder Woman", "Captain America", "Iron Man", "Thor"],
    "Drama": ["The Green Mile", "Schindler's List", "12 Angry Men", "Goodfellas", "The Silence of the Lambs", "A Beautiful Mind", "The Social Network", "Spotlight", "Moonlight", "Parasite"],
    "Comedy": ["The Grand Budapest Hotel", "Superbad", "Bridesmaids", "Shaun of the Dead", "The Hangover", "Deadpool", "The Big Lebowski", "Groundhog Day", "Office Space", "Super Troopers"],
    "Sci-Fi": ["Blade Runner", "The Terminator", "Back to the Future", "Alien", "The Martian", "Arrival", "Ex Machina", "Her", "District 9", "Looper"],
    "Horror": ["The Shining", "Halloween", "A Nightmare on Elm Street", "The Exorcist", "Get Out", "A Quiet Place", "The Conjuring", "It", "Hereditary", "Midsommar"],
    "Romance": ["The Notebook", "Eternal Sunshine of the Spotless Mind", "Before Sunrise", "Casablanca", "Roman Holiday", "La La Land", "500 Days of Summer", "The Fault in Our Stars", "Crazy Rich Asians", "Call Me By Your Name"],
    "Thriller": ["Se7en", "Gone Girl", "The Usual Suspects", "Memento", "Shutter Island", "Gone Baby Gone", "Zodiac", "Prisoners", "Nightcrawler", "Wind River"],
    "Adventure": ["Indiana Jones", "Jurassic Park", "The Lord of the Rings", "Pirates of the Caribbean", "National Treasure", "The Mummy", "Tomb Raider", "Jumanji", "The Goonies", "The Princess Bride"],
    "Animation": ["Toy Story", "Finding Nemo", "The Lion King", "Spirited Away", "Up", "Inside Out", "Coco", "Spider-Man: Into the Spider-Verse", "Zootopia", "Moana"],
    "Biography": ["The Theory of Everything", "The Imitation Game", "Steve Jobs", "The Social Network", "The Wolf of Wall Street", "American Sniper", "Hidden Figures", "The Big Short", "Vice", "Bohemian Rhapsody"],
    "Crime": ["Goodfellas", "The Godfather", "Pulp Fiction", "Reservoir Dogs", "The Departed", "Heat", "Scarface", "Casino", "Donnie Brasco", "The Town"],
    "Family": ["The Lion King", "Finding Nemo", "Toy Story", "Up", "Inside Out", "Coco", "Zootopia", "Moana", "Frozen", "The Incredibles"],
    "Fantasy": ["The Lord of the Rings", "Harry Potter", "The Chronicles of Narnia", "Pan's Labyrinth", "The Princess Bride", "Stardust", "Big Fish", "The NeverEnding Story", "Labyrinth", "The Dark Crystal"],
    "History": ["Schindler's List", "Saving Private Ryan", "Braveheart", "Gladiator", "The Last Samurai", "Apollo 13", "Hidden Figures", "The Imitation Game", "Dunkirk", "1917"],
    "Music": ["La La Land", "Bohemian Rhapsody", "A Star is Born", "Rocketman", "The Greatest Showman", "Moulin Rouge", "Chicago", "Dreamgirls", "Ray", "Walk the Line"],
    "Mystery": ["The Usual Suspects", "Memento", "Shutter Island", "Gone Girl", "The Sixth Sense", "The Others", "The Village", "Identity", "The Prestige", "Inception"],
    "Sport": ["Remember the Titans", "Rocky", "The Blind Side", "Moneyball", "Rush", "Warrior", "Creed", "The Fighter", "Million Dollar Baby", "Chariots of Fire"],
    "War": ["Saving Private Ryan", "Apocalypse Now", "Full Metal Jacket", "Platoon", "The Hurt Locker", "Dunkirk", "1917", "Hacksaw Ridge", "Fury", "Black Hawk Down"]
}

GENRES = [
    "Action", "Adventure", "Animation", "Biography", "Comedy", "Crime", "Drama", "Family",
    "Fantasy", "History", "Horror", "Music", "Mystery", "Romance", "Sci-Fi", "Sport", "Thriller", "War"
]

# --- Utility Functions ---
def fetch_movie(title, year=None):
    params = {'apikey': OMDB_API_KEY, 't': title}
    if year:
        params['y'] = year
    try:
        print(f"Making API request for: {title}")
        response = requests.get(OMDB_URL, params=params, timeout=10)
        print(f"API Response status: {response.status_code}")
        if response.status_code != 200:
            print(f"API Error: HTTP {response.status_code}")
            return {'Response': 'False', 'Error': f'HTTP {response.status_code}'}
        
        data = response.json()
        print(f"API Response: {data.get('Response', 'Unknown')}")
        if data.get('Response') == 'False':
            print(f"API Error: {data.get('Error', 'Unknown error')}")
        
        # Small delay to avoid rate limiting
        time.sleep(0.1)
        return data
    except requests.exceptions.RequestException as e:
        print(f"Request failed for {title}: {e}")
        return {'Response': 'False', 'Error': str(e)}
    except Exception as e:
        print(f"Unexpected error for {title}: {e}")
        return {'Response': 'False', 'Error': str(e)}

def fetch_movies_by_genre(genre, year=None, min_rating=None):
    search_list = GENRE_MOVIES.get(genre, POPULAR_MOVIES)
    random.shuffle(search_list)
    results = []
    
    print(f"Searching through {len(search_list)} movies for genre '{genre}'")
    print(f"Search list: {search_list[:5]}...")  # Show first 5 movies
    
    for title in search_list[:10]:
        print(f"Checking movie: {title}")
        data = fetch_movie(title)
        if data.get('Response') == 'True':
            movie_genres = data.get('Genre', '').lower()
            print(f"  Movie genres: {movie_genres}")
            if genre.lower() in movie_genres:
                print(f"  ✓ Genre match found!")
                if year and data.get('Year') != str(year):
                    print(f"  ✗ Year filter failed: {data.get('Year')} != {year}")
                    continue
                if min_rating:
                    try:
                        movie_rating = float(data.get('imdbRating', 0))
                        if movie_rating < min_rating:
                            print(f"  ✗ Rating filter failed: {movie_rating} < {min_rating}")
                            continue
                    except ValueError:
                        print(f"  ✗ Rating filter failed: invalid rating")
                        continue
                print(f"  ✓ Movie added to results: {title}")
                results.append(data)
        else:
            print(f"  ✗ API response failed for: {title}")
    
    print(f"Total results found: {len(results)}")
    return results

def save_history(entry):
    history = []
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f:
            history = json.load(f)
    history.append(entry)
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history, f)

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f:
            return json.load(f)
    return []

def save_favorite(movie_data):
    favorites = []
    if os.path.exists(FAVORITES_FILE):
        with open(FAVORITES_FILE, 'r') as f:
            favorites = json.load(f)
    if not any(fav.get('Title') == movie_data.get('Title') and fav.get('Year') == movie_data.get('Year') for fav in favorites):
        favorites.append(movie_data)
        with open(FAVORITES_FILE, 'w') as f:
            json.dump(favorites, f)
        return True
    return False

def load_favorites():
    if os.path.exists(FAVORITES_FILE):
        with open(FAVORITES_FILE, 'r') as f:
            return json.load(f)
    return []

def fetch_poster_image(poster_url, size=(200, 280)):
    try:
        if poster_url and poster_url != 'N/A':
            response = requests.get(poster_url)
            img = Image.open(BytesIO(response.content)).convert('RGBA')
            img = img.resize(size, Image.LANCZOS)
            return ctk.CTkImage(light_image=img, dark_image=img, size=size)
    except Exception:
        pass
    img = Image.new('RGBA', size, (220, 220, 220, 255))
    return ctk.CTkImage(light_image=img, dark_image=img, size=size)

def test_api_connection():
    """Test if the OMDB API is working with the current API key"""
    print("Testing OMDB API connection...")
    test_data = fetch_movie("The Matrix")
    if test_data.get('Response') == 'True':
        print("✓ API connection successful!")
        return True
    else:
        print(f"✗ API connection failed: {test_data.get('Error', 'Unknown error')}")
        return False

# Main App
class MovieApp:
    def __init__(self, root):
        self.root = root
        root.title("🎬 CineSeek")
        root.geometry("1100x850")
        root.minsize(900, 750)


        if not test_api_connection():
            messagebox.showerror("API Error", "Failed to connect to OMDB API. Please check your internet connection and API key.")

        # Themes
        self.light_theme = {
            'bg': '#e6f3ff', 'card': '#ffffff',
            'accent': '#0096c7', 'accent_dark': '#0077b6',
            'text': '#1e3a5f', 'output_bg': '#f8fbff', 'output_fg': '#1e3a5f'
        }
        self.dark_theme = {
            'bg': '#0f172a', 'card': '#1e293b',
            'accent': '#7f5af0', 'accent_dark': '#5e3de4',
            'text': '#e0e7ff', 'output_bg': '#1e293b', 'output_fg': '#e0e7ff'
        }

        self.theme = self.light_theme
        self.poster_image = None
        self.current_movie = None

        self.header_font = ("Georgia", 28, "bold")
        self.content_font = ("Segoe UI", 12)

        self.build_ui()
        self.apply_theme()
        self.show_movie_of_the_day()

    def build_ui(self):
        self.root.configure(bg=self.theme['bg'])

        self.topbar = ctk.CTkFrame(self.root, corner_radius=0, fg_color=self.theme['bg'])
        self.topbar.pack(fill='x', pady=(10, 20))

        self.title_label = ctk.CTkLabel(
            self.topbar, text="CineSeek", font=("Georgia", 34, "bold"),
            text_color=self.theme['accent']
        )
        self.title_label.pack(side='top', pady=10)

        self.btn_frame = ctk.CTkFrame(self.topbar, fg_color=self.theme['bg'])
        self.btn_frame.pack(fill='x', pady=5)

        self.toggle_btn = ctk.CTkButton(self.btn_frame, text="🌙", width=40, height=40,
            command=self.toggle_theme, corner_radius=20,
            fg_color=self.theme['accent'], hover_color=self.theme['accent_dark'],
            text_color=self.theme['card'], font=("Arial", 18, "bold"))
        self.toggle_btn.pack(side='right', padx=15)

        self.fav_btn = ctk.CTkButton(self.btn_frame, text="⭐ Favorites",
            command=self.show_favorites, corner_radius=20,
            fg_color=self.theme['accent'], hover_color=self.theme['accent_dark'],
            text_color=self.theme['card'], font=self.content_font)
        self.fav_btn.pack(side='right', padx=10)

        # Card Layout
        self.card = ctk.CTkFrame(self.root, fg_color=self.theme['card'], corner_radius=24, width=950, height=720)
        self.card.place(relx=0.5, rely=0.55, anchor='center')

        # Search Section
        self.search_frame = ctk.CTkFrame(self.card, fg_color=self.theme['card'], corner_radius=16)
        self.search_frame.pack(pady=20, padx=20, fill='x')

        self.movie_entry = ctk.CTkEntry(self.search_frame, placeholder_text="Enter movie name...",
            corner_radius=16, font=self.content_font)
        self.movie_entry.pack(side='left', fill='x', expand=True, padx=10, pady=10)

        self.year_entry = ctk.CTkEntry(self.search_frame, width=100, placeholder_text="Year",
            corner_radius=16, font=self.content_font)
        self.year_entry.pack(side='left', padx=10)

        self.search_btn = ctk.CTkButton(self.search_frame, text="🔍 Search", command=self.search_movie,
            corner_radius=16, fg_color=self.theme['accent'], hover_color=self.theme['accent_dark'],
            text_color=self.theme['card'], font=self.content_font)
        self.search_btn.pack(side='left', padx=10)

        self.history_btn = ctk.CTkButton(self.search_frame, text="📜 History", command=self.show_history,
            corner_radius=16, fg_color=self.theme['accent'], hover_color=self.theme['accent_dark'],
            text_color=self.theme['card'], font=self.content_font)
        self.history_btn.pack(side='left', padx=10)

        # Filter Section
        self.filter_frame = ctk.CTkFrame(self.card, fg_color=self.theme['card'], corner_radius=16)
        self.filter_frame.pack(padx=20, fill='x')

        self.rating_entry = ctk.CTkEntry(self.filter_frame, width=80, placeholder_text=">= Rating",
            corner_radius=16, font=self.content_font)
        self.rating_entry.pack(side='left', padx=10, pady=10)

        self.genre_dropdown = ctk.CTkOptionMenu(self.filter_frame, values=GENRES,
            fg_color=self.theme['accent'], button_color=self.theme['accent_dark'],
            text_color=self.theme['card'], font=self.content_font, command=self.on_genre_select)
        self.genre_dropdown.set("Select Genre")
        self.genre_dropdown.pack(side='left', padx=10)

        self.recommend_btn = ctk.CTkButton(self.filter_frame, text="🎲 Recommend", command=self.recommend_random,
            corner_radius=16, fg_color=self.theme['accent'], hover_color=self.theme['accent_dark'],
            text_color=self.theme['card'], font=self.content_font)
        self.recommend_btn.pack(side='left', padx=10)

        # Movie Display Section
        self.display_frame = ctk.CTkFrame(self.card, fg_color=self.theme['card'], corner_radius=20)
        self.display_frame.pack(fill='both', expand=True, padx=20, pady=20)

        self.poster_label = ctk.CTkLabel(self.display_frame, text="", width=200, height=280, corner_radius=16)
        self.poster_label.pack(side='left', padx=20, pady=20)

        self.output = ctk.CTkTextbox(self.display_frame, wrap="word", state="disabled",
            font=self.content_font, fg_color=self.theme['output_bg'], text_color=self.theme['output_fg'],
            corner_radius=16)
        self.output.pack(side='left', fill='both', expand=True, padx=10, pady=20)

        # Save Favorite Button
        self.save_fav_btn = ctk.CTkButton(self.card, text="💾 Save to Favorites", command=self.save_to_favorites,
            corner_radius=20, fg_color=self.theme['accent'], hover_color=self.theme['accent_dark'],
            text_color=self.theme['card'], font=self.content_font)
        self.save_fav_btn.pack(pady=(0, 20), padx=20, anchor='e')

    # Theme & Display Functions
    def apply_theme(self):
        theme = self.theme
        self.root.configure(bg=theme['bg'])
        self.card.configure(fg_color=theme['card'])
        self.output.configure(fg_color=theme['output_bg'], text_color=theme['output_fg'])

        if self.theme == self.light_theme:
            self.toggle_btn.configure(text="🌙")
            ctk.set_appearance_mode("light")
        else:
            self.toggle_btn.configure(text="☀️")
            ctk.set_appearance_mode("dark")

    def toggle_theme(self):
        self.theme = self.dark_theme if self.theme == self.light_theme else self.light_theme
        self.apply_theme()

    def display_movie(self, data):
        self.current_movie = data
        self.output.configure(state='normal')
        self.output.delete("0.0", ctk.END)
        info = (
            f"Title: {data.get('Title')}\nYear: {data.get('Year')}\nRated: {data.get('Rated')}\n"
            f"Released: {data.get('Released')}\nGenre: {data.get('Genre')}\nDirector: {data.get('Director')}\n"
            f"Actors: {data.get('Actors')}\nPlot: {data.get('Plot')}\nLanguage: {data.get('Language')}\n"
            f"Country: {data.get('Country')}\nAwards: {data.get('Awards')}\n"
            f"IMDB Rating: {data.get('imdbRating')} ({data.get('imdbVotes')} votes)"
        )
        self.output.insert(ctk.END, info)
        self.output.configure(state='disabled')
        self.poster_image = fetch_poster_image(data.get('Poster'))
        self.poster_label.configure(image=self.poster_image)

    def display_message(self, msg):
        self.current_movie = None
        self.output.configure(state='normal')
        self.output.delete("0.0", ctk.END)
        self.output.insert(ctk.END, msg)
        self.output.configure(state='disabled')
        self.poster_label.configure(image=None)

    # --- Core Functionalities ---
    def search_movie(self):
        title = self.movie_entry.get().strip()
        year = self.year_entry.get().strip()
        if not title:
            messagebox.showwarning("Input Error", "Please enter a movie name.")
            return
        data = fetch_movie(title, year if year else None)
        if data.get('Response') == 'True':
            self.display_movie(data)
            save_history({'title': title, 'year': year})
        else:
            self.display_message(f"Movie not found: {title}")

    def show_history(self):
        history = load_history()
        self.output.configure(state='normal')
        self.output.delete("0.0", ctk.END)
        if not history:
            self.output.insert(ctk.END, "No search history found.")
        else:
            for i, entry in enumerate(history[-10:], 1):
                self.output.insert(ctk.END, f"{i}. {entry['title']} ({entry['year']})\n")
        self.output.configure(state='disabled')
        self.poster_label.configure(image=None)

    def show_favorites(self):
        favorites = load_favorites()
        self.output.configure(state='normal')
        self.output.delete("0.0", ctk.END)
        if not favorites:
            self.output.insert(ctk.END, "No favorites saved yet.")
        else:
            for i, fav in enumerate(favorites, 1):
                self.output.insert(ctk.END, f"{i}. {fav.get('Title')} ({fav.get('Year')})\n")
        self.output.configure(state='disabled')
        self.poster_label.configure(image=None)

    def save_to_favorites(self):
        if self.current_movie:
            if save_favorite(self.current_movie):
                messagebox.showinfo("Saved", f"{self.current_movie.get('Title')} added to favorites!")
            else:
                messagebox.showinfo("Already Saved", f"{self.current_movie.get('Title')} is already in favorites.")
        else:
            messagebox.showwarning("No Movie", "No movie to save. Search for a movie first.")

    def recommend_random(self):
        genre = self.genre_dropdown.get().strip()
        year = self.year_entry.get().strip()
        rating = self.rating_entry.get().strip()
        min_rating = float(rating) if rating else None
        year = year if year else None
        if not genre or genre == "Select Genre":
            messagebox.showwarning("Input Error", "Please select a genre for recommendations.")
            return
        
        print(f"Searching for genre: '{genre}'")
        
        movies = fetch_movies_by_genre(genre, year, min_rating)
        print(f"Found {len(movies)} movies for genre '{genre}'")
        
        if movies:
            movie = random.choice(movies)
            self.display_movie(movie)
        else:
            self.display_message(f"No movies found for genre '{genre}' with the given filters.")

    def on_genre_select(self, choice):
        pass

    def show_movie_of_the_day(self):
        movie_title = random.choice(POPULAR_MOVIES)
        data = fetch_movie(movie_title)
        if data.get('Response') == 'True':
            self.display_movie(data)


if __name__ == "__main__":
    root = ctk.CTk()
    app = MovieApp(root)
    root.mainloop()
