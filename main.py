
import tkinter as tk
from config.constants import APP_TITLE, WINDOW_SIZE
from db.db import create_tables
from gui.gui import show_login_screen

create_tables()

root = tk.Tk()
root.title(APP_TITLE)
root.geometry(WINDOW_SIZE)

show_login_screen(root)
root.mainloop()
