# Imports the Pygame library used for 2D game development
import pygame
# Imports the random module to generate random numbers (used for spawning platforms, gaps, etc.)
import random
# Imports system-specific parameters and functions, used here to exit the program safely
import sys
# Imports operating system interfaces, used for file path management and checking file existence
import os
# Imports the JSON library to format and parse save data easily
import json
# Imports the threading library to run processes (like database syncing) in the background without freezing the game
import threading
# Imports base64 encoding to scramble save files so they aren't plain text
import base64
# Imports the MySQL connector to link the game to the Aiven database
import mysql.connector as sql

# Sets a boolean flag to track if the game is in its initial startup phase
startup = True

#===INITIALISATION===
def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    # Tries to find the temporary folder PyInstaller extracts files to during an executable run
    try:
        base_path = sys._MEIPASS
    # If the game is run as a normal Python script, it falls back to the current working directory
    except Exception:
        base_path = os.path.abspath(".")
    # Joins the base path with the file name to return a complete, usable file path
    return os.path.join(base_path, relative_path)

# Initializes all imported pygame modules
pygame.init()
# Initializes the pygame sound/audio module
pygame.mixer.init()

# Defines the target width of the game window
screen_width = 1280
# Defines the target height of the game window
screen_height = 720
# Creates the game window at 1280x720, setting it to fullscreen and scaled to fit the monitor
screen = pygame.display.set_mode((1280, 720), pygame.FULLSCREEN | pygame.SCALED)
# Sets the title of the game window
pygame.display.set_caption("Gravity Run")
# Creates a clock object to track and control the game's frame rate
clock = pygame.time.Clock()

# Loads the game icon image into memory
game_icon = pygame.image.load(resource_path("Icon.png")).convert_alpha()
# Sets the loaded image as the window's icon
pygame.display.set_icon(game_icon)

# Loads the default Cherry theme background image
cherry_image = pygame.image.load(resource_path("Cherry.png")).convert_alpha()
# Stretches/scales the background image to exactly fit the 1280x720 screen
cherry_image = pygame.transform.scale(cherry_image, (1280, 720))

def draw_loading_screen(percent):
    # Clears the screen by filling it with black
    screen.fill((0, 0, 0))
    # Draws the Cherry background image at the top-left corner (0, 0)
    screen.blit(cherry_image, (0, 0))
    # Renders the current loading percentage as text
    loading_text = font.render(f"Loading Assets: {percent}%", True, (0, 0, 0))
    # Places the loading text directly above the progress bar, centered horizontally
    screen.blit(loading_text, (640 - loading_text.get_width() // 2, 300))
    
    # Defines the width of the loading progress bar
    bar_width = 400
    # Defines the height of the loading progress bar
    bar_height = 30
    # Calculates how many pixels wide the green fill should be based on the percentage
    fill = (percent / 100) * bar_width
    
    # Creates the rectangular boundary for the outline of the loading bar
    outline_rect = pygame.Rect(640 - bar_width // 2, 360, bar_width, bar_height)
    # Creates the rectangular boundary for the actual green progress fill
    fill_rect = pygame.Rect(640 - bar_width // 2, 360, fill, bar_height)
    
    # Draws the white outline rectangle onto the screen with a thickness of 2 pixels
    pygame.draw.rect(screen, (255, 255, 255), outline_rect, 2)
    # Draws the solid green progress rectangle onto the screen
    pygame.draw.rect(screen, (0, 255, 0), fill_rect)
    # Updates the actual display monitor with everything drawn so far
    pygame.display.flip()

# Tracks how many assets have currently been loaded
load_count = 0
# The hardcoded total number of assets the game expects to load
total_assets = 25

def smart_load(file_name, scale_size=None):
    # Pulls the global load_count variable to update it inside this function
    global load_count
    # Increments the loaded asset count by 1
    load_count += 1
    # Gets the correct system path for the requested file
    path = resource_path(file_name)
    
    # Checks if the file is an image (PNG or JPG)
    if file_name.endswith((".png", ".jpg")):
        # Loads the image and prepares its transparency
        asset = pygame.image.load(path).convert_alpha()
        # If a specific size was requested, resize the image to that size
        if scale_size:
            asset = pygame.transform.scale(asset, scale_size)
    else:
        # If it's not an image, it assumes it is an audio file and loads it as a Sound object
        asset = pygame.mixer.Sound(path)
        
    # Calculates the percentage of total assets loaded
    percent = int((load_count / total_assets) * 100)
    # Calls the function to update the loading screen visuals
    draw_loading_screen(percent)
    # Returns the fully processed asset (image or sound) back to the variable requesting it
    return asset

#===DIFFICULTY SCALERS===
# Determines how frequently standard platforms spawn
difficulty_scaler = 59
# Determines how frequently gaps in the top/bottom borders spawn
difficulty_scaler2 = 7
# Unused difficulty variable
difficuly_scaler3 = 1

#===GAME VARIABLES===
# Tracks frames to dictate when the next player particle should spawn
player_particle_timer = 0
# List holding all active player particle objects
player_particles = []
# Tracks time for animations (unused in current main loop)
animation_timer = 0
# Tracks specific animation frame instances (unused in current main loop)
animation_instance = 0
# Boolean indicating if the player has triggered a jump
jump = False
# RGB color code variable (unused)
color_code = (255, 0, 0)
# Tracks how long error messages (like database failures) stay on screen
error_timer = 0
# Boolean toggling whether the FPS counter is visible
fps_setting = True
# Frame tracker determining when the next coin will spawn
coin_spawn = 0
# (Duplicate) Tracks how long error messages stay on screen
error_timer = 0
# Boolean tracking if the player is currently on the title screen
title_screen = True
# Boolean tracking if the player has died and is on the game over screen
game_over = False
# Boolean tracking if the settings menu is open
settings = False
# List holding all environmental background particles
particles = []
# Tracks frames to dictate when to spawn new background particles
particle_timer = 0
# Boolean toggling Particle Effects on or off
pfx = True
# Boolean toggling Music on or off (currently unchecked in loop)
music = True
# Boolean toggling Sound Effects on or off
sfx = True
# Boolean tracking if the player is allowed to collide with objects/jump
collider = True
# Boolean triggering the setup of platforms and borders when a new game starts
initial = True
# Frame tracker for platform spawning logic
spawner = 0
# Boolean tracking if a gap in the ceiling/floor is currently being generated
is_spawning_gap = False
# Tracks how long the current gap has been spanning
gap_timer = 0
# Stores the randomly chosen length of the current gap
current_gap_length = 0
# Tracks the player's current run score
score = 0
# Controls the opacity (fade-in) of the game over screen
transparency = 0
# Main loop control variable (unused directly, loop uses 'while True')
running = True
# X-coordinate of the first scrolling background image
background_1 = 0
# X-coordinate of the second scrolling background image (starts right after the first)
background_2 = 1280
# The speed and direction at which backgrounds move leftward
scroll_speed = -1
# Boolean tracking if difficulty selection is active (unused logic in main loop)
difficulty_select = False
# Variable meant to hold the FPS integer
fps = 0
# List holding all active coin objects on screen
coins = []
# Boolean tracking if the shop menu is open
shop = False
# Boolean tracking if a purchase confirmation window is open
buy_box = False
# Boolean tracking if local save data was missing or corrupted
data_not_found = False
# Boolean tracking if the user attempted to buy something without enough coins
buy_error = False
# Boolean tracking if the leaderboard menu is open
leaderboard = False
# Boolean tracking if the profile/username menu is open
profile = False
# Boolean tracking if the game exit confirmation menu is open
quit_menu = False
# Boolean tracking if the user is currently typing in a text box
typing = False

#===ANIMATION VARIABLES===
# Opacity value for the profile menu fade-in
transparency_profile = 0
# RGB color values used for button color states
green = 255
green1 = 255
red_sfx = 0
red_pfx = 0
green_sfx = 255
green_pfx = 255
# Y-coordinate for the main play button
play_button_y = 480
# More RGB state variables for FPS and Shop buttons
red_fps = 255
green_fps = 0
green_shop = 255
# Opacity value for the purchase confirmation box fade-in
transparency_buy = 0
# X-coordinate offset used to slide the main menus (Settings, Title, Shop, Leaderboard) left and right
title_pos = 0
# Opacity value for the quit confirmation box fade-in
transparency_quit = 0

#===CONFIGURATION===
def particle_fx():
    # Brings in the global list of particles and the timer
    global particles, particle_timer
    # Advances the particle timer by 1 frame
    particle_timer += 1
    # If 15 frames have passed, spawn new background particles
    if particle_timer > 15:
        # Loop to create 2 particles at once
        for _ in range(2):
            # Pick a random horizontal X position across the screen
            pos_x = random.randint(0, 1280)
            # Create a small 10x10 rectangle for the particle just above the screen
            new_particle = pygame.Rect(pos_x, -10, 10, 10)
            # Add this new particle to the active list
            particles.append(new_particle)
        # Reset the spawn timer back to 0
        particle_timer = 0
        
    # Iterate through a copy of the particles list (using [:] allows safe removal during looping)
    for particle in particles[:]:
        # Move the particle downward by 2 pixels
        particle.y += 2
        # Draw the particle graphic at its current position
        screen.blit(particles_image, particle)
        # If the particle falls below the bottom of the screen (720px), remove it from memory
        if particle.y > 720:
            particles.remove(particle)

def fps():
    # Grabs the current frames per second from the clock and converts it to a whole string number
    fps = str(int(clock.get_fps()))
    # Renders the FPS text string in black color
    fps_text = font.render(f"FPS: {fps}", True, (0, 0, 0))
    # Draws the FPS text in the top right corner of the screen
    screen.blit(fps_text, (1130, 0))

#===FONTS===
# Loads the standard Outfit font at size 40
font = pygame.font.Font(resource_path("Outfit-Regular.ttf"), 40)
# Loads the stylistic Playwrite font at size 60 for large titles
font_title = pygame.font.Font(resource_path("PlaywriteHU-Regular.ttf"), 60)
# Loads the standard Outfit font at size 20 for smaller subtitles
font_subtitle = pygame.font.Font(resource_path("Outfit-Regular.ttf"), 20)

# Pre-renders static text elements to save processing power during the game loop
game_over_text = font.render("Game Over!", True, (255, 255, 255))
main_menu_text = font.render("Main Menu", True, (255, 255, 255))
restart_text = font.render("Restart", True, (255, 255, 255))
title_text = font_title.render("Gravity Run", True, (0, 0, 0))
play_text = font.render("Play", True, (0, 0, 0))
sub_text = font_subtitle.render("Let the adventure begin!", True, (0, 0, 0))
settings_text = font.render("Settings", True, (0, 0, 0))
sfx_text = font.render("Sound FX", True, (0, 0, 0))
pfx_text = font.render("Particle FX", True, (0, 0, 0))
on_text = font.render("ON", True, (0, 0, 0))
off_text = font.render("OFF", True, (0, 0, 0))
easy_text = font.render("Easy", True, (0, 0, 0))
moderate_text = font.render("Moderate", True, (0, 0, 0))
hard_text = font.render("Hard", True, (0, 0, 0))
error_msg = font_subtitle.render("Data not found! All stats reset!", True, (255, 0, 0))
buy_text = font.render("Buy", True, (255, 255, 255))
cancel_text = font.render("Cancel", True, (255, 255, 255))
fps_text = font.render("Show FPS", True, (0, 0, 0))
cost_skin_text = font.render("$70", True, (0, 0, 0))
cost_theme_text = font.render("$200", True, (0, 0, 0))
quit_text = font.render("Yes", True, (255, 255, 255))

#===ASSETS===
# Loads the coin graphic and scales it to 50x50 pixels
coin_image = smart_load("Coin.png", (50, 50))
# Loads the shop background for the Cherry theme, scaled to fullscreen
shop_cherry = smart_load("Shop - Cherry.png", (1280, 720))
# Loads the shop background for the SciFi theme, scaled to fullscreen
shop_scifi = smart_load("Shop - SciFi.png", (1280, 720))

# Loads and scales the 4 different colored player skins to 50x50 pixels
red_player_image = smart_load("Player_Red.png", (50, 50))
green_player_image = smart_load("Player_Green.png", (50, 50))
yellow_player_image = smart_load("Player_Yellow.png", (50, 50))
blue_player_image = smart_load("Player_Blue.png", (50, 50))

# Loads and scales the corresponding colored particle effects for each skin
blue_particle_image = smart_load("Blue_Particle.png", (10, 10))
green_particle_image = smart_load("Green_Particle.png", (10, 10))
yellow_particle_image = smart_load("Yellow_Particle.png", (10, 10))
red_particle_image = smart_load("Red_Particle.png", (10, 10))

# Loads platform block textures for the Cherry and SciFi themes
grass_cherry = smart_load("Grass_Cherry.png", (50, 50))
grass_scifi = smart_load("Grass_SciFi.png", (50, 50))
# Loads the SciFi gameplay background image
scifi_image = smart_load("SciFi.png", (1280, 720))

# Loads environmental background particles for Cherry theme
particles_cherry = smart_load("Particles_Cherry.png", (20, 20))
# Makes the background color of the Cherry particle completely transparent based on its top-left pixel color
particles_cherry.set_colorkey(particles_cherry.get_at((0, 0)))
# Loads environmental background particles for SciFi theme
particles_scifi = smart_load("Particles_SciFi.png", (20, 20))
# Makes the background color of the SciFi particle completely transparent
particles_scifi.set_colorkey(particles_scifi.get_at((0, 0)))

# Loads UI button graphics
red_button_image = smart_load("Green_Button.png", (200, 100))
green_button_image = smart_load("Red_Button.png", (200, 100))
back_button_image = smart_load("Back_Button.png", (50, 50))

# Loads profile and close window button icons
profile_button_image = smart_load("Profile_Button.png", (50 , 50))
close_button_image = smart_load("Exit_Button.png", (50, 50))

# Loads sound effects as Pygame Sound objects
coin_sfx = smart_load("Coin_Collect.wav")
jump_sfx = smart_load("Jump_SFX.wav")
bg_music = smart_load("Cherry_Music.mp3")
transition_sfx = smart_load("Transition_SFX.wav")

#===SQL CONNECTOR===
# Dictionary storing the credentials required to connect to the external MySQL database
db_config = {"host": "mysql-1c132f4a-cs-project-2026-27.a.aivencloud.com",
    "username": "avnadmin",
    "port": 26033,
    "password": "AVNS_KZRHsuSsRfLKgPlFEyB",
    "database": "GravityRun"}

def get_top_scores():
    # Pulls the global leaderboard variable so it can be overwritten with new data
    global leaderboard_data
    try:
        # Establishes a connection to the MySQL database using the dictionary credentials
        db = sql.connect(host=db_config["host"],
                     port=db_config["port"],
                     username=db_config["username"],
                     password=db_config["password"],
                     database=db_config["database"])
        # Creates a cursor object used to execute SQL queries
        cursor = db.cursor()
        # Executes an SQL command to fetch the top 10 players based on HighScore
        cursor.execute("SELECT UserName, HighScore FROM Leaderboards ORDER BY HighScore DESC LIMIT 10")
        # Fetches all rows returned by the query and saves them to the global variable
        leaderboard_data = cursor.fetchall()
    except Exception as e:
        # If the connection or query fails, print the error to the terminal
        print("Leaderboard data fetch error", e)
    # Saves any changes made during the database transaction
    db.commit()
    # Closes the cursor to free up resources
    cursor.close()
    # Severs the connection to the database
    db.close()

def online_offline(status):
    try:
        # Opens a connection to the database
        db = sql.connect(host=db_config["host"],
                     port=db_config["port"],
                     username=db_config["username"],
                     password=db_config["password"],
                     database=db_config["database"])
        # Creates a cursor to execute commands
        cursor = db.cursor()
        # Prepares a tuple containing the new status (1 for online, 0 for offline) and the player's unique ID
        values = (status, game_data["user_id"])
        # Updates the specific player's online status in the database using their ID
        cursor.execute("UPDATE Players SET Status=%s WHERE UserID=%s", values)
    except Exception as e:
        # Prints an error if the status update fails
        print("Online Updater Error", e)

def cloud_sync(game_data):
    try:
        # Opens a connection to the database for syncing progress
        db = sql.connect(host=db_config["host"],
                     port=db_config["port"],
                     username=db_config["username"],
                     password=db_config["password"],
                     database=db_config["database"])
        # Creates a cursor for SQL commands
        cursor = db.cursor()
        # Prepares a tuple with the current username and coin count
        values = (game_data["user_name"], game_data["total_coins"], game_data["high_score"], game_data["user_id"])
        value1 = (game_data["high_score"], game_data["user_id"])
        # Pushes the local username and coin count to the remote database
        cursor.execute("UPDATE Players SET UserName=%s, TotalCoins=%s, HighScore=%s WHERE UserID=%s", values)
        cursor.execute("UPDATE Leaderboards SET HighScore=%s WHERE UserID=%s", value1)
        # Commits the transaction to make the change permanent
        db.commit()
    except Exception as e:
        # Prints an error if the cloud sync fails
        print("Cloud save error", e)

def new_player():
    global game_data
    try:
        # Opens a connection to the database to generate a new unique ID
        db = sql.connect(host=db_config["host"],
                     port=db_config["port"],
                     username=db_config["username"],
                     password=db_config["password"],
                     database=db_config["database"])
        # Creates a cursor that returns SQL rows as Python dictionaries instead of tuples
        cursor = db.cursor()
        # Initialises the values to be inserted in the server
        values = (game_data["user_id"], game_data["user_name"], game_data["total_coins"])
        value2 = (game_data["user_id"], game_data["user_name"])
        # Cursor executes the query along with the set of values provided
        cursor.execute("INSERT INTO Players (UserID, UserName, Status, TotalCoins) VALUES (%s, %s, 0, %s)", values)
        cursor.execute("INSERT INTO Leaderboards (UserID, UserName, HighScore) VALUES (%s, %s, 0)", value2)
        db.commit()
        cursor.close()
        db.close()
    except Exception as e:
        print("Player creation error", e)
def new_username():
    try:
        # Opens a connection to the database to generate a new unique ID
        db = sql.connect(host=db_config["host"],
                     port=db_config["port"],
                     username=db_config["username"],
                     password=db_config["password"],
                     database=db_config["database"])
        # Creates a cursor that returns SQL rows as Python dictionaries instead of tuples
        cursor = db.cursor(dictionary=True)
        # Retrieves the highest existing UserID from the database
        cursor.execute("SELECT UserID FROM Players ORDER BY UserID DESC LIMIT 1")
        # Fetches that single highest ID record
        result = cursor.fetchone()
        
        # If the database is completely empty (no users yet), assign ID 1
        if result is None:
            return 1
        # Otherwise, take the highest ID found, add 1, and return it as the new ID
        return int(result["UserID"]) + 1
    except Exception as e:
        # If the query fails, fallback to ID 1 to prevent crashing
        print("New user ID creation error", e)
        return 1

# Initializes the leaderboard_data variable to None before attempting a fetch
leaderboard_data = None

#===FILE HANDLING===
# A tuple containing all the valid string keys for shop items
shop_data = ("yellow", "green", "red", "blue", "scifi")
# Defines the local filename where save data will be stored
SAVE_FILE = "gravity_run_data.json"

def save_data(data):
    # Converts the Python dictionary representing game data into a JSON formatted string
    json_string = json.dumps(data)
    # Converts that text string into UTF-8 encoded bytes
    raw_bytes = json_string.encode("utf-8")
    # Scrambles the raw bytes using Base64 encoding to prevent easy cheating/editing by players
    scrambled_bytes = base64.b64encode(raw_bytes)
    # Opens the save file in write-binary ("wb") mode
    with open(SAVE_FILE, "wb") as f:
        # Writes the scrambled Base64 data to the file
        f.write(scrambled_bytes)

def generate_initial_username():
    # Generates a random massive number to append to the end of a guest username
    suffix = str(random.randint(0, 10000000000))
    # Returns the formatted random username (e.g., Player_123456789)
    return f"Player_{suffix}"

def load_data():
    global data_not_found
    # Constructs the baseline structure for a brand new player's save file
    default_data = {"user_id": new_username(), "user_name": generate_initial_username(), "high_score": 0, "total_coins": 0, "owned_skins": ["Red"], "owned_themes": ["Cherry"]}
    
    # If the save file does not exist on the computer, return the default new player data
    if not os.path.exists(SAVE_FILE):
        return default_data
        
    try:
        # Opens the save file in read-binary ("rb") mode
        with open(SAVE_FILE, "rb") as f:
            # Reads the scrambled contents
            scrambled_bytes = f.read()
        # Un-scrambles the Base64 data back into standard bytes
        raw_bytes = base64.b64decode(scrambled_bytes)
        # Converts those standard bytes back into a UTF-8 text string
        json_string = raw_bytes.decode("utf-8")
        # Parses the JSON string back into a Python dictionary and returns it
        return json.loads(json_string)
    except:
        # If any step of decoding/parsing fails (corrupted data), flag the error and return default data
        data_not_found = True
        return default_data

# Runs the load function at startup and stores the player's info into game_data
game_data = load_data()

# Spawns a new thread if data is not found to update the server
if data_not_found:
    threading.Thread(target=new_player, daemon=True).start()

#===MUSIC CONFIG===
# A dictionary linking theme string names to their respective music file paths
music_library = {
    "cherry": resource_path("Cherry_Music.mp3"),
    "scifi": resource_path("SciFi_Music.mp3")
}
# Tracks which music track is currently playing to prevent restarting it unnecessarily
current_active_theme = None

def switch_music(theme_key, loops=-1, transition_time=2000):
    global current_active_theme
    # If the requested music is already playing, do nothing and exit the function
    if theme_key == current_active_theme:
        return
    # If music is currently playing, smoothly fade it out over the transition time (default 2 seconds)
    if pygame.mixer.music.get_busy():
        pygame.mixer.music.fadeout(transition_time)
    # Loads the newly requested music file into the audio mixer
    pygame.mixer.music.load(music_library[theme_key])
    # Starts playing the new music. -1 means loop indefinitely. It fades in over the transition time.
    pygame.mixer.music.play(loops, fade_ms=transition_time)
    # Updates the tracker so the game knows this track is now active
    current_active_theme = theme_key

# Initially loads the Cherry theme music into the mixer at startup
pygame.mixer.music.load(music_library["cherry"])

#===PLAYER CONFIG===
# Sets the width and height of the player's hitbox
player_size = 50
# Defines the starting horizontal position of the player
player_x = 300
# Defines the starting vertical position of the player
player_y = 360
# Creates the mathematical rectangle that acts as the player's physical hitbox
player = pygame.Rect(player_x, player_y, player_size, player_size)

#===BUTTON CONFIGURATIONS===
# The invisible jump button spans the entire 1280x720 screen
jump_button = pygame.Rect(0, 0, 1280, 720)
# Creates a hitbox for the Sound FX toggle button in the settings menu
sfx_button = pygame.Rect(600, 150, 200, 100)
# Creates a hitbox for the Particle FX toggle button in the settings menu
pfx_button = pygame.Rect(600, 550, 200, 100)
# Creates a hitbox for the FPS toggle button in the settings menu
fps_button = pygame.Rect(600, 350, 200, 100)
# Creates a hitbox for the "Back" button to exit the shop (position shifts with screen sliding)
back_shop_button = pygame.Rect(title_pos + 1280 + 10, 10, 50, 50)
# Creates a hitbox for the standard top-left "Back" button
back_button = pygame.Rect(10, 10, 50, 50)
# Creates hitboxes for difficulty buttons (currently not integrated into gameplay loop)
easy_button = pygame.Rect(640 - 100, 220 - 20, 200, 100)
moderate_button = pygame.Rect(640 - 100, 320, 200, 100)
hard_button = pygame.Rect(640 - 100, 420 + 20, 200, 100)
# Creates a hitbox for the "Back" button inside the settings menu
back_settings_button = pygame.Rect(title_pos - 1280 + 10, 10, 50, 50)
# Creates a hitbox for the Restart button on the game over screen
restart_button = pygame.Rect(1280 // 2 - 250, 400, 200, 100)
# Creates a hitbox for the Main Menu return button on the game over screen
main_menu_button = pygame.Rect(1280 // 2 + 50, 400, 200, 100)
# Creates a hitbox for the "Back" button inside the profile menu
back_profile_button = pygame.Rect(223, 130, 50, 50)

#===PLATFORMS===
# Defines that platforms are 50x50 pixels blocks
platform_height = 50
# Empty list that will hold all active platform rectangles that spawn in the middle of the screen
platforms = []
# Tracker used to time when the next platform spawns
spawn = 0
# The speed at which obstacles and ground move towards the left side of the screen
platform_speed = 7

#===PHYSICS VARIABLES===
# The strength of gravity pulling the player up or down
gravity = 0.6
# The player's current vertical speed
velocity = 0
# A multiplier determining whether gravity pulls down (1) or up (-1)
gravitational_direction = 1

#===GAME LOOP===
# Extracts the loaded username to display in menus
text = game_data.get("user_name", "")
# Defaults the visual variables before the loop starts
background_image = cherry_image
player_image = red_player_image
grass_image = grass_cherry
particles_image = particles_cherry
shop_image = shop_cherry

# Starts looping the currently loaded music
pygame.mixer.music.play(-1)
# Sets the master music volume to 100%
pygame.mixer.music.set_volume(1)

# Sets the default particle color to red
player_particle_image = red_particle_image
# List for sprite animations (unused)
sprite_animations = []
# Marks the end of the loading phase
startup = False
# Flag that will break the while loop and exit the game if True
exit = False

# Spawns a background thread immediately to save the player's data to the cloud
threading.Thread(target=cloud_sync, args=(game_data, ), daemon=True).start()
# Spawns a background thread immediately to mark the player as 'Online' (status 1) in the database
threading.Thread(target=online_offline, args=(1, ), daemon=True).start()
# Fetches the top 10 players from the database immediately
get_top_scores()

# The main infinite loop that runs every frame of the game
while True:

    # Scans for user inputs like mouse clicks, key presses, or hitting the window's close (X) button
    for event in pygame.event.get():
        # If the user clicks the X button on the application window
        if event.type == pygame.QUIT:
            # Tell the loop to stop running
            exit = True
            break

        # Code block handling keyboard input when modifying the username in the profile menu
        if profile and typing:
            # Triggers whenever a character is typed on the keyboard
            if event.type == pygame.TEXTINPUT:
                # Limits the username length to a maximum of 15 characters
                if len(text) < 15:
                    # Appends the newly typed character to the text string
                    text += event.text
            # Triggers for specific control keys
            if event.type == pygame.KEYDOWN:
                # If the user presses Backspace
                if event.key == pygame.K_BACKSPACE:
                    # Slices the last character off the text string to simulate deletion
                    text = text[:-1]

        # Handles all mouse clicks or touchscreen taps, ensuring the loading screen is gone first
        if event.type == pygame.MOUSEBUTTONDOWN or event.type == pygame.FINGERDOWN and not startup:
                
                # If the user clicks 'Yes' inside the quit confirmation box
                if quit_menu and quit_button.collidepoint(event.pos):
                    # Shut down the Pygame engine
                    pygame.quit()
                    # Fully exit the Python script
                    sys.exit()
                    
                # If the user clicks 'Cancel' inside the quit confirmation box
                if quit_menu and cancel_button.collidepoint(event.pos):
                    # Closes the quit confirmation box
                    quit_menu = False
                    # Resets its fade-in animation
                    transparency_quit = 0
                    
                # If the user clicks the Leaderboard button on the main menu
                if title_screen and leaderboard_button.collidepoint(event.pos):
                    # Opens the leaderboard menu
                    leaderboard = True
                    
                # If the user clicks the Profile/Avatar button on the main menu
                if title_screen and profile_button.collidepoint(event.pos):
                    # Opens the profile menu
                    profile = True
                    
                # If the user clicks the primary Play button to start the game
                if title_screen and not settings and not quit_menu and play_button.collidepoint(event.pos) and not profile:
                    # Turns off the title screen
                    title_screen = False
                    # Triggers the level construction logic
                    initial = True
                    # Enables difficulty selection (though actual gameplay logic bypasses difficulty choice currently)
                    difficulty_select = True
                    # Plays the menu click sound if SFX is enabled
                    if sfx:
                        transition_sfx.play()
                        
                # If the user clicks the Close button while inside the Profile menu
                if profile and title_screen and close_button.collidepoint(event.pos):
                    # Exits the profile menu
                    profile = False
                    # Stops text box editing mode
                    typing = False
                    # Ensures quit menu isn't triggered
                    quit_menu = False
                    # Disables Pygame's keyboard text capture
                    pygame.key.stop_text_input()
                    
                # If the user clicks the primary Close (X) button on the main menu itself
                if not profile and title_screen and close_button.collidepoint(event.pos):
                    # Opens the quit confirmation prompt
                    quit_menu = True
                    
                # If gameplay is active and the user clicks anywhere on the screen (jump button covers entire screen)
                if collider and not title_screen and not game_over and jump_button.collidepoint(event.pos):
                    # Sets jump boolean to true to reverse gravity on the next frame calculation
                    jump = True
                    
                # If the player died and clicks 'Restart'
                if game_over  and restart_button.collidepoint(event.pos):
                    # Turns off game over screen
                    game_over = False
                    # Resets run score to zero
                    score = 0
                    # Resets player speed to zero
                    velocity = 0
                    # Resets fade out animation
                    transparency = 0
                    # Empties all level structures (middle, top, bottom)
                    platforms = []
                    upper_border = []
                    lower_border = []
                    # Triggers level reconstruction
                    initial = True
                    # Snaps player back to the middle of the screen
                    player.y = 360
                    if sfx:
                        transition_sfx.play()
                        
                # If the player died and clicks 'Main Menu'
                if game_over  and main_menu_button.collidepoint(event.pos):
                    # Reactivates the main title screen
                    title_screen = True
                    game_over = False
                    settings = False
                    score = 0
                    velocity = 0
                    transparency = 0
                    platforms = []
                    upper_border = []
                    lower_border = []
                    initial = True
                    player.y = 360
                    if sfx:
                        transition_sfx.play()
                        
                # If the user clicks the Settings button on the main menu
                if title_screen and not quit_menu and settings_button.collidepoint(event.pos) and not profile:
                    # Opens the settings menu screen (which triggers camera slide logic)
                    settings = True
                    
                # If the user clicks 'Back' while inside settings
                if settings and back_settings_button.collidepoint(event.pos) and not profile:
                    # Closes settings menu
                    settings = False
                    
                # If the user clicks 'Back' while inside the shop
                if shop and back_shop_button.collidepoint(event.pos):
                    # Closes the shop menu
                    shop = False
                    
                # If the user clicks 'Back' while viewing the leaderboard
                if leaderboard and back_leaderboard_button.collidepoint(event.pos):
                    # Closes the leaderboard screen
                    leaderboard = False
                    
                # If the user clicks the Shop button on the main menu
                if title_screen and not profile and not quit_menu and shop_button.collidepoint(event.pos):
                    # Opens the shop menu
                    shop = True
                    
                # If the player clicks 'Back' during active gameplay
                if not title_screen and back_button.collidepoint(event.pos):
                    # Returns to the title screen and resets all active level variables
                    title_screen = True
                    game_over = False
                    settings = False
                    score = 0
                    velocity = 0
                    transparency = 0
                    platforms = []
                    upper_border = []
                    lower_border = []
                    initial = True
                    player.y = 360
                    difficulty_select= True
                    # Forcibly saves current data to file
                    save_data(game_data)
                    # Syncs current data to the cloud
                    threading.Thread(target=cloud_sync, args=(game_data, ), daemon=True).start()
                    
                # If the user clicks the Sound FX toggle
                if settings and sfx_button.collidepoint(event.pos):
                    # Flips the boolean state on or off
                    if sfx:
                        sfx = False
                    else:
                        sfx = True
                        
                # If the user clicks the Particle FX toggle
                if settings and pfx_button.collidepoint(event.pos):
                    # Flips the boolean state on or off
                    if pfx:
                        pfx = False
                    else:
                        pfx = True
                        
                # If the user clicks the FPS display toggle
                if settings and fps_button.collidepoint(event.pos):
                    # Flips the boolean state on or off
                    if fps_setting:
                        fps_setting = False
                    else:
                        fps_setting = True
                        
                # Code block handling all Shop menu interactions
                if shop:
                    # If clicking the Blue Skin button
                    if blue_player_button.collidepoint(event.pos):
                        # Checks if the user does NOT own it yet
                        if "blue" not in game_data["owned_skins"]:
                            # Sets up the purchase confirmation variables
                            asset = "Blue Skin"
                            shop_id = 4
                            cost = 20
                            buy_box = True
                        # If the user DOES own it
                        else:
                            # If it's not currently equipped, equip it and change particles
                            if player_image != blue_player_image:
                                player_image = blue_player_image
                                player_particle_image = blue_particle_image
                                
                    # If clicking the Yellow Skin button
                    if yellow_player_button.collidepoint(event.pos):
                        if "yellow" not in game_data["owned_skins"]:
                            asset = "Yellow Skin"
                            shop_id = 1
                            cost = 20
                            buy_box = True
                        else:
                            if player_image != yellow_player_image:
                                player_image = yellow_player_image
                                player_particle_image = yellow_particle_image
                                
                    # If clicking the Green Skin button
                    if green_player_button.collidepoint(event.pos):
                        if "green" not in game_data["owned_skins"]:
                            asset = "Green Skin"
                            shop_id = 2
                            cost = 20
                            buy_box = True
                        else:
                            if player_image != green_player_image:
                                player_image = green_player_image
                                player_particle_image = green_particle_image
                                
                    # If clicking the Red Skin button (Default skin, always owned)
                    if red_player_button.collidepoint(event.pos):
                        if player_image != red_player_image:
                            player_image = red_player_image
                            player_particle_image = red_particle_image
                            
                    # If clicking the default Cherry Theme
                    if cherry_theme_button.collidepoint(event.pos):
                        # Equips the theme, swapping all textures and music
                        if background_image != cherry_image:
                                background_image = cherry_image
                                particles_image = particles_cherry
                                grass_image = grass_cherry
                                shop_image = shop_cherry
                                switch_music("cherry")
                                
                    # If clicking the SciFi Theme
                    if scifi_theme_button.collidepoint(event.pos):
                        if "scifi" not in game_data["owned_themes"]:
                            asset = "SciFi Theme"
                            shop_id = 5
                            cost = 100
                            buy_box = True
                        else:
                            # Equips the theme, swapping all textures and music
                            if background_image != scifi_image:
                                background_image = scifi_image
                                particles_image = particles_scifi
                                grass_image = grass_scifi
                                shop_image = shop_scifi
                                switch_music("scifi")
                                
                    # If the user clicks 'Cancel' inside a purchase window
                    if cancel_button.collidepoint(event.pos):
                        # Hides purchase box and resets its fade in
                        buy_box = False
                        transparency_buy = 0
                        
                    # If the user clicks 'Buy' to confirm a purchase
                    if buy_button.collidepoint(event.pos):
                        # Validates if they have enough coins (cost - 1 logic implies exact amount works)
                        if game_data["total_coins"] < cost - 1:
                            # Triggers insufficient funds error message
                            buy_error = True
                        else:
                            # Processes the transaction based on the specific shop_id
                            if shop_id == 1:
                                game_data["owned_skins"].append(shop_data[0])
                                game_data["total_coins"] -= 20
                            if shop_id == 2:
                                game_data["owned_skins"].append(shop_data[1])
                                game_data["total_coins"] -= 20
                            if shop_id == 4:
                                game_data["owned_skins"].append(shop_data[3])
                                game_data["total_coins"] -= 20
                            if shop_id == 5:
                                game_data["owned_themes"].append(shop_data[4])
                                game_data["total_coins"] -= 100
                            # Saves the updated inventory and coins to the local JSON file
                            save_data(game_data)
                        # Closes the purchase window regardless of success or failure
                        buy_box = False

                # Code block handling Profile menu interactions
                if profile:
                    # Defines hitboxes specifically for the typing field and update button
                    typing_rect = pygame.Rect(320, 310, 300, 50)
                    update_button = pygame.Rect(845//2 - 100 + 300 - 25, 240 + 50 + 100, 200 + 50, 100)
                    
                    # If the user clicks inside the text input box
                    if typing_rect.collidepoint(event.pos):
                        # Turns on typing mode
                        typing = True
                        # Commands Pygame to start capturing keyboard inputs
                        pygame.key.start_text_input()
                    # If they click anywhere else EXCEPT the update button
                    elif not update_button.collidepoint(event.pos):
                        # Disables typing mode
                        typing = False
                        pygame.key.stop_text_input()

                    # If typing mode is active and they click 'Update'
                    if typing:
                        if update_button.collidepoint(event.pos):
                            # Overwrites the user_name in memory with the newly typed text
                            game_data.update({"user_name": text})
                            # Saves the new name locally
                            save_data(game_data)
                            # Syncs the new name to the database cloud
                            threading.Thread(target=cloud_sync, args=(game_data, ), daemon=True).start()
                            # Turns off typing mode
                            typing = False
                            pygame.key.stop_text_input()
                            
    # Break out of the infinite while loop if the quit command was issued
    if exit:
        break
        
    #===GAME MAIN===
    # Redraws the screen completely black every frame to wipe the old frame clean
    screen.fill((0, 0, 0))
    
    # Executes code specifically for active gameplay (not the main menu)
    if not title_screen:
        # 1. Background scrolls regardless (looks cool behind the menu)
        # Shifts both background images to the left based on scroll speed
        background_1 += scroll_speed
        background_2 += scroll_speed
        
        # If the first background moves completely off the left side of the screen
        if background_1 <= -1280:
            # Teleport it to the right side of the second background seamlessly
            background_1 = background_2 + 1280
        # If the second background moves completely off the left side
        if background_2 <= -1280:
            # Teleport it to the right side of the first background
            background_2 = background_1 + 1280
            
        # Draw both background images at their calculated scrolling X positions
        screen.blit(background_image, (background_1, 0))
        screen.blit(background_image, (background_2, 0))

        #===KEY PRESS IDENTIFIER===
        # (This section is simplified for logic flow but follows user code structure)
        # Captures the state of every key on the keyboard
        key = pygame.key.get_pressed()
        # If Spacebar is pressed OR the screen was tapped, AND the player is currently grounded (collider is True)
        if (key[pygame.K_SPACE] or jump) and collider:
            # If gravity is currently pulling DOWN
            if gravitational_direction == 1:
                # Reverse gravity to pull UP
                gravitational_direction = -1
                # Reset jump trigger
                jump = False
                # Play audio
                if sfx:
                    jump_sfx.play()
            # If gravity is currently pulling UP
            else:
                # Reverse gravity to pull DOWN
                gravitational_direction = 1
                # Reset jump trigger
                jump = False
                # Play audio
                if sfx:
                    jump_sfx.play()

        #===GAME OVER IDENTIFIER===
        # Checks if the player has fallen off the bottom, flown off the top, or been pushed off the left side
        if player.y > 720 or player.y < 0 or player.x < 0:
            # Triggers game over state
            game_over = True
            # Backs up final run data to the cloud
            # Checks if the current run score beats the saved high score
            if score > game_data["high_score"]:
                # Replaces high score
                game_data["high_score"] = score
                # Saves new high score locally
                save_data(game_data)
                threading.Thread(target=cloud_sync, args=(game_data, ), daemon=True).start()


        #===PHYSICS AND GAME===
        # Increments platform spawn timer
        spawn += 1
        # Increases player vertical velocity by gravity (acceleration)
        velocity += gravity*gravitational_direction
        # Moves the player hitbox vertically based on current velocity
        player.y += velocity
        # Draws the player sprite at their updated coordinates
        screen.blit(player_image, player)

        #===PLATFORM LOGIC===
        # Once the spawn timer surpasses the difficulty threshold
        if spawn > difficulty_scaler:
            # Randomly determine a Y height for the new middle platform structure
            platform_y = random.randint(120, 720 - 120 - platform_height)
            # Randomly decide how many blocks long this platform will be (1 to 6)
            length = random.randint(1, 6)
            # Create an empty list to hold this specific cluster of blocks
            new_platform = []
            
            # Loop to generate each individual block making up the platform length
            for extra_length in range(0,length*platform_height, platform_height):
                # Create a 50x50 block, pushing it further right based on the loop iteration
                new_part = pygame.Rect(1280 + extra_length, platform_y, platform_height, platform_height)
                # Add this block to the cluster
                new_platform.append(new_part)
                
            # Add the entire cluster to the master list of all moving platforms
            platforms.append(new_platform)
            # Reset spawn timer back to 0
            spawn = 0

        #===PLAYER PARTICLE EFFECTS===
        # Increments timer for player trailing particles
        player_particle_timer += 1
        if player_particle_timer > 2:
            # Creates a tiny 10x10 particle at the player's X, but slightly randomized Y position for variety
            player_particles.append(pygame.Rect(player.x, random.randint(player.y, player.y + 50), 10, 10))
            # Reset timer
            player_particle_timer = 0
            
        # Iterates through active player particles safely
        for player_particle in player_particles[:]:
            # Deletes the particle if it has floated completely off the left side
            if player_particle.x < -10:
                player_particles.remove(player_particle)
            # Draws the colored particle onto the screen
            screen.blit(player_particle_image, player_particle)
            # Moves the particle leftward at the same speed as the game world
            player_particle.x -= platform_speed

        #===INITIALISER===
        # Runs exactly once when a new run starts to generate the initial level layout
        if initial:
            # Code to reset player position unless in difficulty select (currently unused logic)
            if not difficulty_select:
                player = pygame.Rect(player_x, player_y, player_size, player_size)
                screen.blit(player_image, player)
                
            # Empties the master platform collector
            all_platforms = []
            # Disables initializer so this block doesn't loop
            initial = False
            # Clears the top and bottom borders
            upper_border = []
            lower_border = []
            
            # Determines randomly how long the first gaps will be
            gap_length = random.randint(3, 8)
            # Randomly decides if gaps spawn on top (1) or bottom (0)
            gap_pos = random.randint(0, 1)
            # Unused chance variable
            gap_chance = random.randint(0, 5)
            
            # Fills the entire top ceiling with 50x50 blocks across the whole 1280px screen
            for A in range(0, 1351, platform_height):
                upper_parts = pygame.Rect(A, 0, platform_height, platform_height)
                upper_border.append(upper_parts)
                
            # Fills the entire bottom floor with 50x50 blocks across the whole 1280px screen (Y=670)
            for B in range(0, 1351, platform_height):
                upper_parts = pygame.Rect(B, 670, platform_height, platform_height)
                upper_border.append(upper_parts) # NOTE: This appends bottom blocks to upper_border variable mistakenly

        #===UPPER / LOWER BORDER SPAWNERS===
        # Logic to continue feeding blocks into the ceiling/floor dynamically as the game moves
        if not is_spawning_gap:
            # 50% chance to start creating a gap instead of solid blocks
            if random.randint(0, 1) == 0:
                # Trigger gap generation
                is_spawning_gap = True
                # Decide length of gap (3 to 8 blocks)
                current_gap_length = random.randint(3, 8)
                # Decide if gap is on floor or ceiling
                gap_pos = random.randint(0, 1)
                # Reset gap progress
                gap_timer = 0
                
        # If currently generating blocks while factoring in gaps
        if is_spawning_gap:
            # Spaces out the spawning using the secondary difficulty scaler
            if spawn % difficulty_scaler2 == 0:
                # If gap is meant for bottom, only spawn block on top
                if gap_pos == 0:
                    lower_border.append(pygame.Rect(1300, 670, 50, 50))
                # If gap is meant for top, only spawn block on bottom
                else:
                    upper_border.append(pygame.Rect(1300, 0, 50, 50))
                # Count one block worth of gap progress
                gap_timer += 1
            # If the required number of gap blocks has passed, stop the gap logic
            if gap_timer >= current_gap_length:
                is_spawning_gap = False
                
        # List comprehensions to destroy off-screen ceiling and floor blocks to save RAM
        upper_border = [r for r in upper_border if r.x > -100]
        lower_border = [r for r in lower_border if r.x > -100]
        
        # Combines the top and bottom blocks into the master collision list
        all_platforms = upper_border + lower_border
        # Unpacks the clustered middle platforms and adds them to the master list individually
        for part in platforms:
            all_platforms.extend(part)
            
        # Iterates through every block on the screen
        for platform in all_platforms[:]:
            # Draws the grass block graphic
            screen.blit(grass_image, platform)
            # Moves the block leftward to create the illusion of forward movement
            platform.x -= platform_speed
            
            # Checks if any floating coins have spawned inside this solid block
            for coin in coins:
                if coin.colliderect(platform):
                    # If so, delete the coin so it isn't impossible to grab
                    coins.remove(coin)
                    
            # Removes the middle platforms from memory once they pass the left edge
            if platform.x < (-1)*platform_height:
                all_platforms.remove(platform)

        #===COLLISION CHECKER===
        # Pre-set collider to false, assuming the player is floating mid-air
        collider = False
        
        # Scans through every block in existence
        for platform in all_platforms[:]:
            # If the player's hitbox overlaps with the block's hitbox
            if player.colliderect(platform):
                # Calculate how deep the player pushed horizontally into the block
                overlap_x = player.right - platform.left
                overlap_y = None
                
                # If hitting the left side wall of a block (front-facing crash)
                if 0 < overlap_x < 15 and abs(velocity) > 0.5:
                    # Push player back out so they get dragged to their death
                    player.right = platform.left
                    collider = False
                    
                # If gravity is pulling DOWN (walking on floor or top of block)
                elif gravitational_direction == 1:
                    # Only calculate if the player is actively falling down
                    if velocity > 0:
                        # Calculate how deep they sank into the floor
                        overlap_y = player.bottom - platform.top
                        # If it's a realistic landing depth
                        if 0 < overlap_y < (abs(velocity) + 2):
                            # Snap player exactly to the top surface of the block
                            player.bottom = platform.top
                            # Stop vertical falling momentum
                            velocity = 0
                            # Grant the player permission to jump/switch gravity again
                            collider = True
                            
                # If gravity is pulling UP (walking on ceiling or underside of block)
                else:
                    # Only calculate if the player is actively falling "up"
                    if velocity < 0:
                        # Calculate how deep they sank into the ceiling
                        overlap_y = platform.bottom - player.top
                        if 0 < overlap_y < (abs(velocity) + 2):
                            # Snap player exactly to the bottom surface of the block
                            player.top = platform.bottom
                            # Stop vertical rising momentum
                            velocity = 0
                            # Grant permission to jump/switch gravity
                            collider = True
                            
        #===SCORE RENDERER===
        # Creates a transparent canvas for the Game Over dark overlay
        game_over_rect = pygame.Surface((854, 480), pygame.SRCALPHA)
        # If enabled, draw the FPS counter
        if fps_setting:
            fps()
            
        # While alive and playing
        if not game_over and not title_screen:
            # Increase score by 1 every single frame (survival time)
            score += 1
            # Render the dynamic score number
            score_text = font.render(f"Your Score: {int(score)}", True, (255, 255, 255))
            # Draw score text at the bottom left
            screen.blit(score_text, (0, 720 - score_text.get_height()))
            # Draw the back button graphic
            screen.blit(back_button_image, (10, 10))
            # Render the player's total banked coins
            coin_text = font.render(f"Total Coins: {int(game_data['total_coins'])}", True, (255, 255, 255))
            # Draw coin text at the bottom center
            screen.blit(coin_text, (400, 720 - coin_text.get_height()))

        #===COIN SPAWNER===
        # Increment coin spawn timer
        coin_spawn += 1
        # If threshold met (roughly once a second at 60fps)
        if coin_spawn > 59:
            # Reset timer
            coin_spawn = 0
            # Spawn a coin offscreen to the right at a random height, bounded within the screen limits
            coins.append(pygame.Rect(1280, random.randint(60, 1280 - 60 - 50), 50, 50))
            
        # Safely loop through all active coins
        for coin in coins[:]:
            # Draw the coin graphic
            screen.blit(coin_image, coin)
            # Move the coin leftward towards the player
            coin.x -= platform_speed
            
            # If the coin flies past the player offscreen, delete it
            if coin.x < -50:
                coins.remove(coin)
                continue
                
            # If the player physically touches the coin
            if player.colliderect(coin):
                # Add 1 to their bank
                game_data["total_coins"] += 1
                # Save changes locally instantly
                save_data(game_data)
                # Remove collected coin from the screen
                coins.remove(coin)
                # Play sound effect if enabled
                if sfx:
                    coin_sfx.play()
                    
        #===AFTER EFFECTS===
        # Triggers ambient background particles if setting is on
        if pfx:
            particle_fx()
            
        # Re-defines the jump button hitbox to cover the whole screen constantly
        jump_button = pygame.Rect(0, 0, 1280, 720)
        
        #===GAME OVER SCREEN===
        if game_over:
            # Slowly increases darkness of the red game-over overlay until it hits maximum threshold (150 opacity)
            if transparency < 150:
                transparency += 5
            # Fills the surface with transparent red
            game_over_rect.fill((255, 0, 0, transparency))
            
            # Renders final score text
            score_text = font.render(f"Your Score: {int(score)}", True, (255, 255, 255))
            
            # Defines hitboxes for game over menu buttons
            restart_button = pygame.Rect(845//2 - 100, 240 + 50 + 100, 200, 100)
            main_menu_button = pygame.Rect(845//2 - 100 + 300 - 25, 240 + 50 + 100, 200 + 50, 100)
            
            # Draws the transparent red box in the middle of the screen
            screen.blit(game_over_rect, (213, 120))
            
            # Draws the "Game Over!" text
            screen.blit(game_over_text, (427 - game_over_text.get_width()//2, 240 - 50))
            # Draws the final score string
            screen.blit(score_text, (427 - game_over_text.get_width()//2, 240))
            
            # Renders and draws the player's personal best High Score in yellow text
            hs_text = font.render(f"High Score: {int(game_data['high_score'])}", True, (255, 255, 0))
            screen.blit(hs_text, (427 - hs_text.get_width()//2 + 20 + 10 + 5 + 2, 300))
            
            # Draws a dark red rectangle for the Restart button, then layers the text on top
            pygame.draw.rect(screen, (97, 8, 2), restart_button)
            screen.blit(restart_text, (427 - restart_text.get_width()//2 - 5, 240 + 70 + 100))
            
            # Draws a dark red rectangle for the Main Menu button, then layers text on top
            pygame.draw.rect(screen, (97, 8, 2), main_menu_button)
            screen.blit(main_menu_text, (427 - main_menu_text.get_width()//2 - 5 + 300, 240 + 70 + 100))

    # Handles logic when NOT playing (Main Menu, Settings, Shop, Leaderboards)
    else:
        # Sets the target camera position based on which sub-menu is active
        # 1280 is left (Settings), 0 is middle (Title), -1280 is right (Shop), -2560 is far right (Leaderboard)
        if settings:
            target_pos = 1280
        elif shop:
            target_pos = -1280
        elif leaderboard:
            target_pos = -2560
        else:
            target_pos = 0

        # Mathematical logic smoothly sliding the camera (title_pos) towards the target position at 64 pixels per frame
        if title_pos < target_pos:
            title_pos = min(title_pos + 64, target_pos)
        elif title_pos > target_pos:
            title_pos = max(title_pos - 64, target_pos)

        # Defines massive 1280x720 rects for each menu screen that slide left and right based on title_pos
        settings_rect = (title_pos - 1280, 0, 1280, 720)
        title_rect = (title_pos, 0, 1280, 720)
        shop_rect = (title_pos + 1280, 0, 1280, 720)
        leaderboard_rect = (title_pos + 2560, 0, 1280, 720)

        # Draws the appropriate backgrounds onto those sliding panels
        screen.blit(background_image, settings_rect)
        screen.blit(background_image, title_rect)
        screen.blit(shop_image, shop_rect)
        screen.blit(background_image, leaderboard_rect)

        # Renders the text labels inside the Settings panel
        screen.blit(sfx_text, (title_pos - 1280 + 300, 150))
        screen.blit(pfx_text, (title_pos - 1280 + 300, 550))
        screen.blit(fps_text, (title_pos - 1280 + 300, 350))
        # Renders the large "Shop" title inside the Shop panel
        screen.blit(font_title.render("Shop", True, (0, 0, 0)), (title_pos + 1280 + 1280//2 - font_title.render("Shop", True, (0, 0, 0)).get_width()//2, 10))

        # Checks SFX toggle status to draw a Green "ON" button or Red "OFF" button inside Settings
        if sfx:
            screen.blit(green_button_image, (title_pos - 1280 + 600, 125))
            screen.blit(on_text, (title_pos - 1280 + 660, 150))
        else:
            screen.blit(red_button_image, (title_pos - 1280 + 600, 125))
            screen.blit(off_text, (title_pos - 1280 + 660, 150))

        # Checks PFX toggle status to draw a Green "ON" or Red "OFF" button
        if pfx:
            screen.blit(green_button_image, (title_pos - 1280 + 600, 525))
            screen.blit(on_text, (title_pos - 1280 + 660, 550))
        else:
            screen.blit(red_button_image, (title_pos - 1280 + 600, 525))
            screen.blit(off_text, (title_pos - 1280 + 660, 550))

        # Checks FPS toggle status to draw a Green "ON" or Red "OFF" button
        if fps_setting:
            screen.blit(green_button_image, (title_pos - 1280 + 600, 325))
            screen.blit(on_text, (title_pos - 1280 + 660, 350))
        else:
            screen.blit(red_button_image, (title_pos - 1280 + 600, 325))
            screen.blit(off_text, (title_pos - 1280 + 660, 350))

        # Re-defines and draws the Settings back button so its hit box moves dynamically with the sliding screen
        back_settings_button = pygame.Rect(title_pos - 1280 + 10, 10, 50, 50)
        pygame.draw.rect(screen, (100, 100, 100), back_settings_button)
        screen.blit(back_button_image, back_settings_button)

        # Defines clickable hitboxes for the various skin items inside the Shop panel
        yellow_player_button = pygame.Rect(title_pos + 1280 + 172, 240, 150, 200)
        green_player_button = pygame.Rect(title_pos + 1280 + 389, 240, 150, 200)
        red_player_button = pygame.Rect(title_pos + 1280 + 606, 240, 150, 200)
        blue_player_button = pygame.Rect(title_pos + 1280 + 863, 240, 150, 200)

        # Defines hitboxes for the themes inside the Shop panel
        cherry_theme_button = pygame.Rect(title_pos + 1280 + 172, 500, 310, 200)
        scifi_theme_button = pygame.Rect(title_pos + 1280 + 612, 500, 310, 200)

        # Evaluates ownership status for the Yellow skin to determine button text ($20, Owned, or Active)
        if "yellow" in game_data["owned_skins"]:
            if yellow_player_image != player_image:
                surf = font.render("Owned", True, (0, 0, 0))
            else:
                surf = font.render("Active", True, (0, 0, 0))
        else:
            surf = font.render("$20", True, (0, 0, 0))
        screen.blit(surf, surf.get_rect(centerx=yellow_player_button.centerx, y=395))

        # Evaluates ownership status for the Green skin
        if "green" in game_data["owned_skins"]:
            if green_player_image != player_image:
                surf = font.render("Owned", True, (0, 0, 0))
            else:
                surf = font.render("Active", True, (0, 0, 0))
        else:
            surf = font.render("$20", True, (0, 0, 0))
        screen.blit(surf, surf.get_rect(centerx=green_player_button.centerx, y=395))

        # Evaluates status for the Red skin (Player always owns default red)
        if red_player_image != player_image:
            surf = font.render("Owned", True, (0, 0, 0))
        else:
            surf = font.render("Active", True, (0, 0, 0))
        screen.blit(surf, surf.get_rect(centerx=red_player_button.centerx, y=395))

        # Evaluates ownership status for the Blue skin
        if "blue" in game_data["owned_skins"]:
            if blue_player_image != player_image:
                surf = font.render("Owned", True, (0, 0, 0))
            else:
                surf = font.render("Active", True, (0, 0, 0))
        else:
            surf = font.render("$20", True, (0, 0, 0))
        screen.blit(surf, surf.get_rect(centerx=blue_player_button.centerx - 23, y=395))

        # Evaluates status for the default Cherry theme (Always owned)
        if cherry_image != background_image:
            surf = font.render("Owned", True, (0, 0, 0))
        else:
            surf = font.render("Active", True, (0, 0, 0))
        screen.blit(surf, surf.get_rect(centerx=cherry_theme_button.centerx, y=595+surf.get_height() + 10))

        # Evaluates ownership status for the SciFi theme
        if "scifi" in game_data["owned_themes"]:
            if scifi_image != background_image:
                surf = font.render("Owned", True, (0, 0, 0))
            else:
                surf = font.render("Active", True, (0, 0, 0))
        else:
            surf = font.render("$100", True, (0, 0, 0))
        screen.blit(surf, surf.get_rect(centerx=scifi_theme_button.centerx, y=595+surf.get_height() + 10))

        # Creates the sliding back button for the Shop
        back_shop_button = pygame.Rect(title_pos + 1280 + 10, 10, 50, 50)
        screen.blit(back_button_image, back_shop_button)
        
        # Defines buttons used in the purchase confirmation overlay
        cancel_button = pygame.Rect(845//2 - 100 + 300 - 25, 240 + 50 + 100, 200 + 50, 100)
        buy_button = pygame.Rect(845//2 - 100, 240 + 50 + 100, 200, 100)

        # Logic rendering the purchase confirmation overlay if buy_box flag is active
        if buy_box and shop:
            # Fades in the red background mask
            if transparency_buy < 150:
                transparency_buy += 5
            buy_box_rect = pygame.Surface((854, 480), pygame.SRCALPHA)
            buy_box_rect.fill((255, 0, 0, transparency_buy))
            screen.blit(buy_box_rect, (213, 120))
            
            # Displays exactly what item is being purchased and for how much
            confirmation_text = font.render(f"Do you want to buy {asset}?", True, (255, 255, 255))
            screen.blit(confirmation_text, (320, 240))
            cost_text = font.render(f"Cost: {cost}", True, (255, 255, 255))
            screen.blit(cost_text, (320, 300))
            
            # Re-defines and draws the Buy and Cancel button graphics
            buy_button = pygame.Rect(845//2 - 100, 240 + 50 + 100, 200, 100)
            cancel_button = pygame.Rect(845//2 - 100 + 300 - 25, 240 + 50 + 100, 200 + 50, 100)
            screen.blit(red_button_image, buy_button)
            screen.blit(red_button_image, (cancel_button.x + 25, cancel_button.y))
            
            # Overlays the text on those buttons
            screen.blit(buy_text, (427 - buy_text.get_width()//2 - 5, 240 + 70 + 100))
            screen.blit(cancel_text, (427 - cancel_text.get_width()//2 - 5 + 300, 240 + 70 + 100))
        else:
            # Resets fade animation if the box is closed
            transparency_buy = 0

        # Renders the main Title text and subtitle onto the central panel
        screen.blit(title_text, (1280 // 2 - title_text.get_width() // 2 + title_pos, 100))
        screen.blit(sub_text, (1280 // 2 - sub_text.get_width() // 2 + title_pos, 220))

# Creates the Settings button hitbox, draws its graphic, and adds text
        settings_button = pygame.Rect(1280 // 2 - 400 + title_pos, 480, 200, 100)
        screen.blit(green_button_image, settings_button)
        screen.blit(settings_text, (1280 // 2 - 400 + 100 - settings_text.get_width() // 2 + title_pos, 480 + 30))

        # Creates the main Play button hitbox, draws its graphic, and adds text
        play_button = pygame.Rect(1280 // 2 - 100 + title_pos, 480, 200, 100)
        screen.blit(green_button_image, play_button)
        screen.blit(play_text, (1280 // 2 - play_text.get_width() // 2 + title_pos, play_button_y + 30))

        # Creates the Leaderboard button hitbox below the Play button, draws its graphic, and overlays text
        leaderboard_btn_text = font.render("Leaderboards", True, (0, 0, 0))
        leaderboard_button = pygame.Rect(1280 // 2 - 100 + title_pos, 600, 200, 100)
        screen.blit(green_button_image, leaderboard_button)
        screen.blit(leaderboard_btn_text, (1280 // 2 - leaderboard_btn_text.get_width() // 2 + title_pos, 600 + 30))

        # Renders text used for the Shop button, creates its hitbox, draws it, and overlays text
        shop_text = font.render("Shop", True, (0, 0, 0))
        shop_button = pygame.Rect(1280 // 2 + 200 + title_pos, 480, 200, 100)
        screen.blit(green_button_image, shop_button)
        screen.blit(shop_text, (1280 // 2 + 200 + 100 - shop_text.get_width() // 2 + title_pos, 480 + 30))

        # Logic determining whether to render error text based on the error timer
        if error_timer < 255:
            # Code to fade the error text (unused directly because alpha isn't applied smoothly here)
            error_timer += 2
        # Fades text opacity logic
        error_msg.set_alpha(255 - error_timer)
        # If the local JSON load failed initially, display the warning on screen
        if data_not_found:
            screen.blit(error_msg, (1280 // 2 - error_msg.get_width() // 2, 700))

        # If a purchase failed due to low funds, display a specific error briefly
        if buy_error:
            # Resets timer to show a new error
            error_timer = 0
            # Prepares text surface
            error_msg = font_subtitle.render("Not enough coins!", True, (255, 0, 0))
            # Resets boolean
            buy_error = False

        # Leaderboard menu text rendering
        leaderboard_title = font_title.render("Leaderboard", True, (0, 0, 0))
        screen.blit(leaderboard_title, (title_pos + 2560 + 1280 // 2 - leaderboard_title.get_width() // 2, 10))

        # Back button for exiting Leaderboard panel
        back_leaderboard_button = pygame.Rect(title_pos + 2560 + 10, 10, 50, 50)
        pygame.draw.rect(screen, (100, 100, 100), back_leaderboard_button)
        screen.blit(back_button_image, back_leaderboard_button)

        # Profile button rendering (top left)
        profile_button = pygame.Rect(10 + title_pos, 10, 50, 50)
        screen.blit(profile_button_image, profile_button)

        # Renders the close window button (top right)
        close_button = pygame.Rect(1280 - 60 + title_pos, 10, 50, 50)
        screen.blit(close_button_image, close_button)

        # Rendering actual leaderboard data retrieved from MySQL
        # Starting vertical height
        Y = 150
        # Check if the global variable actually has data inside it
        if leaderboard_data:
            # Loop through the database rows pulled
            for user in leaderboard_data:
                # Render Username text
                name = font.render(user[0], True, (0, 0, 0))
                # Render corresponding High Score integer text
                score_value = font.render(str(user[1]), True, (0, 0, 0))
                # Push elements visually into the far right panel (+2560 offset)
                screen.blit(name, (title_pos + 2560 + 300, Y))
                screen.blit(score_value, (title_pos + 2560 + 900, Y))
                # Shift Y down 50 pixels for the next row
                Y += 50
        else:
            # Displays if fetch hasn't finished or failed entirely
            screen.blit(font.render("Loading...", True, (0, 0, 0)), (title_pos + 2560 + 300, Y))

        # Overlay window for the Profile editor
        if profile:
            # Fade-in effect for red background
            if transparency_profile < 150:
                transparency_profile += 5
            profile_rect = pygame.Surface((854, 480), pygame.SRCALPHA)
            profile_rect.fill((255, 0, 0, transparency_profile))
            screen.blit(profile_rect, (213, 120))
            
            # Displays user's current exact Name string above the text box
            usr = font.render(f"Name: {text}", True, (255, 255, 255))
            screen.blit(usr, (320, 240))
            
            # Defines UI buttons specifically mapped into the profile overlay
            typing_rect = pygame.Rect(320, 310, 300, 50)
            update_button = pygame.Rect(845//2 - 100 + 300 - 25, 240 + 50 + 100, 200 + 50, 100)
            screen.blit(red_button_image, (update_button.x + 25, update_button.y))
            
            # Visual feedback on the typing rectangle based on boolean state
            if typing:
                # White box if actively typing
                pygame.draw.rect(screen, (255, 255, 255), typing_rect)
            else:
                # Grey box if inactive
                pygame.draw.rect(screen, (100, 100, 100), typing_rect)
                
            # Text layout for buttons
            update_text = font.render("Update", True, (255, 255, 255))
            screen.blit(update_text, (427 - update_text.get_width()//2 - 5 + 300, 240 + 70 + 100))
            
            # Profile overlay's exit button
            close_button = pygame.Rect(213+854-50, 120, 50, 50)
            screen.blit(close_button_image, close_button)

        # Overlay window asking for Quit Confirmation
        if quit_menu:
            # Background mask fade-in logic
            if transparency_quit < 150:
                transparency_quit += 5
            quit_box_rect = pygame.Surface((854, 480), pygame.SRCALPHA)
            quit_box_rect.fill((255, 0, 0, transparency_quit))
            screen.blit(quit_box_rect, (213, 120))
            
            # Message asking if they want to exit
            confirmation_text = font.render(f"Are you sure you want to quit?", True, (255, 255, 255))
            screen.blit(confirmation_text, (320, 240))
            
            # Setting up functional exit or cancel buttons
            quit_button = pygame.Rect(845//2 - 100, 240 + 50 + 100, 200, 100)
            cancel_button = pygame.Rect(845//2 - 100 + 300 - 25, 240 + 50 + 100, 200 + 50, 100)
            screen.blit(red_button_image, quit_button)
            screen.blit(red_button_image, (cancel_button.x + 25, cancel_button.y))
            
            # Positioning strings over those buttons
            screen.blit(quit_text, (427 - quit_text.get_width()//2 - 5, 240 + 70 + 100))
            screen.blit(cancel_text, (427 - cancel_text.get_width()//2 - 5 + 300, 240 + 70 + 100))
            
            # Redefining the close button for the quit window overlay specifically
            close_button = pygame.Rect(213+854-50, 120, 50, 50)
            screen.blit(close_button_image, close_button)

    pygame.display.flip()
    # Caps the while-loop frame execution so the game runs at exactly 60 frames per second
    clock.tick(60)

# Once the while loop ends (exit=True), update SQL Database to mark player offline (status 0)
online_offline(0)
# Kills Pygame engine cleanly
pygame.quit()
# Exits the underlying Python terminal execution cleanly
sys.exit()
